from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.models.ticket import Ticket
from src.models.ticket_history import TicketHistory
from src.models.ratings import Rating
from src.models.user import User, RoleEnum
from src.models.user_profile import UserProfile
from src.exceptions.exceptions import RepositoryError
from src.utils.logger import logger


def get_tickets(agent_id: int | None, db: Session):
    """Every ticket, or only the ones currently assigned to one agent."""
    try:
        q = db.query(Ticket.id, Ticket.status, Ticket.priority, Ticket.category_name, Ticket.assigned_to)
        if agent_id is not None:
            q = q.filter(Ticket.assigned_to == agent_id)
        return q.all()
    except SQLAlchemyError as e:
        logger.exception("DB error loading tickets for analytics")
        raise RepositoryError("Unable to load tickets") from e


def get_times(ticket_ids: list[int], db: Session):
    """Returns ({ticket_id: when it was raised}, {ticket_id: when it was resolved})."""
    if not ticket_ids:
        return {}, {}
    try:
        rows = (db.query(TicketHistory.ticket_id, func.min(TicketHistory.created_at), func.max(TicketHistory.resolved_at))
                .filter(TicketHistory.ticket_id.in_(ticket_ids)).group_by(TicketHistory.ticket_id).all())
    except SQLAlchemyError as e:
        logger.exception("DB error loading ticket times")
        raise RepositoryError("Unable to load ticket times") from e
    return {r[0]: r[1] for r in rows if r[1]}, {r[0]: r[2] for r in rows if r[2]}


def get_ratings(agent_id: int | None, db: Session):
    """(stars, agent who holds the ticket) for every rating."""
    try:
        q = db.query(Rating.stars, Ticket.assigned_to).join(Ticket, Ticket.id == Rating.ticket_id)
        if agent_id is not None:
            q = q.filter(Ticket.assigned_to == agent_id)
        return q.all()
    except SQLAlchemyError as e:
        logger.exception("DB error loading ratings for analytics")
        raise RepositoryError("Unable to load ratings") from e


def get_agents(db: Session):
    try:
        return (db.query(User.id, User.name, UserProfile.team)
                .outerjoin(UserProfile, UserProfile.user_id == User.id)
                .filter(User.role == RoleEnum.AGENT).order_by(User.name).all())
    except SQLAlchemyError as e:
        logger.exception("DB error loading agents for analytics")
        raise RepositoryError("Unable to load agents") from e