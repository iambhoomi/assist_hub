from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, joinedload

from src.models.ratings import Rating
from src.models.ticket import Ticket
from src.exceptions.exceptions import RepositoryError
from src.utils.logger import logger


def add_rating(ticket_id: int, stars: int, comment: str | None, db: Session):
    try:
        rating = Rating(ticket_id=ticket_id, stars=stars, comments=comment)
        db.add(rating)
        db.commit()
        db.refresh(rating)
        return rating
    except SQLAlchemyError as e:
        db.rollback()
        logger.exception("DB error adding rating for ticket_id=%s", ticket_id)
        raise RepositoryError("Unable to save rating") from e


def get_rating_by_ticket(ticket_id: int, db: Session):
    try:
        return db.query(Rating).filter(Rating.ticket_id == ticket_id).first()
    except SQLAlchemyError as e:
        logger.exception("DB error loading rating for ticket_id=%s", ticket_id)
        raise RepositoryError("Unable to load rating") from e


def get_all_rating(db: Session):
    try:
        return (
            db.query(Rating)
            .options(joinedload(Rating.ticket).options(joinedload(Ticket.users), joinedload(Ticket.assignee)))
            .order_by(Rating.id.desc())
            .all()
        )
    except SQLAlchemyError as e:
        logger.exception("DB error loading ratings")
        raise RepositoryError("Unable to load ratings") from e