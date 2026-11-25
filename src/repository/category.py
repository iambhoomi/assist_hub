from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.models.category import Category
from src.models.user import User
from src.exceptions.exceptions import RepositoryError
from src.utils.logger import logger


def get_approved(db: Session):
    try:
        return db.query(Category).filter(Category.is_approved.is_(True)).order_by(Category.name).all()
    except SQLAlchemyError as e:
        logger.exception("DB error loading categories")
        raise RepositoryError("Unable to load categories") from e


def get_pending(db: Session):
    """Suggestions, with the name of whoever suggested each one."""
    try:
        return (db.query(Category, User.name).outerjoin(User, User.id == Category.suggested_by)
                .filter(Category.is_approved.is_(False)).order_by(Category.id.desc()).all())
    except SQLAlchemyError as e:
        logger.exception("DB error loading suggestions")
        raise RepositoryError("Unable to load suggestions") from e


def get_by_name(name: str, db: Session):
    try:
        return db.query(Category).filter(func.lower(Category.name) == name.strip().lower()).first()
    except SQLAlchemyError as e:
        logger.exception("DB error finding category")
        raise RepositoryError("Unable to find category") from e


def get_by_id(category_id: int, db: Session):
    try:
        return db.query(Category).filter(Category.id == category_id).first()
    except SQLAlchemyError as e:
        raise RepositoryError("Unable to find category") from e


def create(name: str, description: str | None, approved: bool, suggested_by: int | None, db: Session):
    try:
        category = Category(name=name, description=description, is_approved=approved, suggested_by=suggested_by)
        db.add(category)
        db.commit()
        db.refresh(category)
        return category
    except SQLAlchemyError as e:
        db.rollback()
        logger.exception("DB error creating category")
        raise RepositoryError("Unable to create category") from e


def approve(category: Category, db: Session):
    try:
        category.is_approved = True
        db.commit()
        return category
    except SQLAlchemyError as e:
        db.rollback()
        logger.exception("DB error approving category")
        raise RepositoryError("Unable to approve category") from e


def delete(category: Category, db: Session):
    try:
        db.delete(category)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        logger.exception("DB error deleting category")
        raise RepositoryError("Unable to delete category") from e