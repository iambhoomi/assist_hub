from sqlalchemy.orm import Session

from src.repository import category as category_repo
from src.schemas.category import SuggestionOut
from src.exceptions.exceptions import RepositoryError, ServiceError
from src.exceptions.ticket import TicketConflict, TicketNotFound, InvalidCategory
from src.utils.logger import logger


def list_categories(db: Session):
    """Approved categories only. This feeds the dropdown."""
    try:
        return category_repo.get_approved(db)
    except RepositoryError as e:
        raise ServiceError("Unable to load categories") from e


def list_suggestions(db: Session):
    try:
        rows = category_repo.get_pending(db)
    except RepositoryError as e:
        raise ServiceError("Unable to load suggestions") from e
    return [SuggestionOut(id=c.id, name=c.name, description=c.description, suggested_by=who) for c, who in rows]


def create_category(name: str, db: Session):
    """Manager adds a category directly. If it was a pending suggestion, it becomes approved."""
    try:
        existing = category_repo.get_by_name(name, db)
        if existing and existing.is_approved:
            raise TicketConflict(f'"{existing.name}" already exists.')
        category = category_repo.approve(existing, db) if existing else category_repo.create(name, None, True, None, db)
    except RepositoryError as e:
        raise ServiceError("Unable to add the category") from e
    logger.info("category created id=%s", category.id)
    return category


def approve_category(category_id: int, db: Session):
    try:
        category = category_repo.get_by_id(category_id, db)
        if category is None:
            raise TicketNotFound("Suggestion not found.")
        if category.is_approved:
            raise TicketConflict("That category is already in the list.")
        category = category_repo.approve(category, db)
    except RepositoryError as e:
        raise ServiceError("Unable to approve the category") from e
    logger.info("category approved id=%s", category_id)
    return category


def remove_category(category_id: int, db: Session):
    """Removes an approved category or dismisses a suggestion. Tickets keep their category name."""
    try:
        category = category_repo.get_by_id(category_id, db)
        if category is None:
            raise TicketNotFound("Category not found.")
        category_repo.delete(category, db)
    except RepositoryError as e:
        raise ServiceError("Unable to remove the category") from e
    logger.info("category removed id=%s", category_id)


def get_category(name: str, db: Session):
    """The category row for a name, or None. Never raises, because it only decorates a ticket."""
    try:
        return category_repo.get_by_name(name, db)
    except RepositoryError:
        return None


def resolve_for_ticket(name: str, note: str | None, user_id: int, approved: bool, db: Session):
    """Returns (category name, is_new_suggestion).
    A known name is used as it is. An unknown name becomes a suggestion (or a real category when a manager sets it)."""
    try:
        existing = category_repo.get_by_name(name, db)
        if existing:
            return existing.name, False
        if not approved and not note:
            raise InvalidCategory("That category isn't on our list yet. Add a short description so a manager can review it.")
        category = category_repo.create(name, note, approved, user_id, db)
    except RepositoryError as e:
        raise ServiceError("Unable to save the category") from e
    return category.name, not approved