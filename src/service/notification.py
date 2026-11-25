from sqlalchemy.orm import Session

from src.repository import notification as notification_repo
from src.schemas.notification import notification_out
from src.service import connection
from src.exceptions.exceptions import RepositoryError, ServiceError
from src.utils.logger import logger


def notify(db: Session, user_id: int, message: str, ticket_id: int | None = None) -> None:
    """Saves the notification, then pushes it live. Never breaks the action that called it."""
    try:
        n = notification_repo.create_notification(user_id, message, ticket_id, db)
        connection.push({"type": "notification", "notification": notification_out(n).model_dump(mode="json")},
                        user_ids=[user_id])
    except Exception:
        logger.exception("could not notify user_id=%s", user_id)


def notify_managers(db: Session, message: str, ticket_id: int | None = None) -> None:
    try:
        manager_ids = notification_repo.get_manager_ids(db)
    except RepositoryError:
        logger.exception("could not load managers to notify")
        return
    for manager_id in manager_ids:
        notify(db, manager_id, message, ticket_id)


def get_notifications(user_id: int, db: Session) -> dict:
    try:
        items = notification_repo.get_notifications(user_id, db)
        unread = notification_repo.count_unread(user_id, db)
    except RepositoryError as e:
        raise ServiceError("Unable to load notifications") from e
    return {"unread": unread, "items": [notification_out(n) for n in items]}


def mark_all_read(user_id: int, db: Session) -> None:
    try:
        notification_repo.mark_all_read(user_id, db)
    except RepositoryError as e:
        raise ServiceError("Unable to update notifications") from e