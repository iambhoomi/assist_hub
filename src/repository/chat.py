from datetime import datetime, timezone

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.models.chat_history import ChatHistory
from src.models.user import User
from src.exceptions.exceptions import RepositoryError
from src.utils.logger import logger


def add_message(ticket_id: int, sender_id: int, text: str, db: Session):
    try:
        msg = ChatHistory(
            ticket_id=ticket_id, sender=str(sender_id), message=text,
            created_at=datetime.now(timezone.utc).replace(tzinfo=None),  # naive UTC
        )
        db.add(msg)
        db.commit()
        db.refresh(msg)
        return msg
    except SQLAlchemyError as e:
        db.rollback()
        logger.exception("DB error saving message ticket_id=%s", ticket_id)
        raise RepositoryError("Unable to save message") from e


def get_messages(ticket_id: int, db: Session):
    try:
        return (db.query(ChatHistory).filter(ChatHistory.ticket_id == ticket_id)
                .order_by(ChatHistory.id.asc()).all())
    except SQLAlchemyError as e:
        logger.exception("DB error loading messages ticket_id=%s", ticket_id)
        raise RepositoryError("Unable to load messages") from e


def get_names(ids: set[int], db: Session) -> dict[int, str]:
    if not ids:
        return {}
    try:
        rows = db.query(User.id, User.name).filter(User.id.in_(ids)).all()
        return {r.id: r.name for r in rows}
    except SQLAlchemyError as e:
        logger.exception("DB error loading user names")
        raise RepositoryError("Unable to load names") from e