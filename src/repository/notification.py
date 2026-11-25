from datetime import datetime, timezone

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.models.notification import Notification
from src.models.user import User, RoleEnum
from src.exceptions.exceptions import RepositoryError
from src.utils.logger import logger


def create_notification(user_id: int, message: str, ticket_id: int | None, db: Session):
    try:
        n = Notification(user_id=user_id, ticket_id=ticket_id, message=message, is_read=False,
                         created_at=datetime.now(timezone.utc).replace(tzinfo=None))
        db.add(n)
        db.commit()
        db.refresh(n)
        return n
    except SQLAlchemyError as e:
        db.rollback()
        logger.exception("DB error creating notification user_id=%s", user_id)
        raise RepositoryError("Unable to save notification") from e


def get_notifications(user_id: int, db: Session, limit: int = 50):
    try:
        return (db.query(Notification).filter(Notification.user_id == user_id)
                .order_by(Notification.id.desc()).limit(limit).all())
    except SQLAlchemyError as e:
        logger.exception("DB error loading notifications user_id=%s", user_id)
        raise RepositoryError("Unable to load notifications") from e


def count_unread(user_id: int, db: Session) -> int:
    try:
        return db.query(Notification).filter(Notification.user_id == user_id, Notification.is_read.is_(False)).count()
    except SQLAlchemyError as e:
        raise RepositoryError("Unable to count notifications") from e


def mark_all_read(user_id: int, db: Session) -> None:
    try:
        db.query(Notification).filter(Notification.user_id == user_id, Notification.is_read.is_(False)).update({"is_read": True})
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        logger.exception("DB error marking notifications read user_id=%s", user_id)
        raise RepositoryError("Unable to update notifications") from e


def get_manager_ids(db: Session) -> list[int]:
    try:
        return [r.id for r in db.query(User.id).filter(User.role == RoleEnum.MANAGER).all()]
    except SQLAlchemyError as e:
        raise RepositoryError("Unable to load managers") from e