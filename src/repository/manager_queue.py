from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import SQLAlchemyError

from src.models.manager_queue import ManagerQueue
from src.models.ticket import Ticket
from src.exceptions.exceptions import RepositoryError
from src.exceptions.queue import QueueNotFound
from src.utils.logger import logger


def add_to_queue(ticket_id: int, customer_id: int, db: Session):
    """Add a newly raised ticket to the manager queue."""
    try:
        queue = ManagerQueue(ticket_id=ticket_id, user_id=customer_id, escalate=False)
        db.add(queue)
        db.commit()
        db.refresh(queue)
        logger.info("Ticket %s added to manager queue", ticket_id)
        return queue
    except SQLAlchemyError as e:
        db.rollback()
        logger.exception("Failed to add ticket %s to manager queue", ticket_id)
        raise RepositoryError("Failed to add ticket to manager queue") from e


def escalate(ticket_id: int, db: Session):
    """Mark a ticket as escalated in the manager queue."""
    try:
        queue = db.query(ManagerQueue).filter(ManagerQueue.ticket_id == ticket_id).first()
        if not queue:
            raise QueueNotFound()
        queue.escalate = True
        db.commit()
        db.refresh(queue)
        return queue
    except SQLAlchemyError as e:
        db.rollback()
        logger.exception("Failed to escalate ticket %s in manager queue", ticket_id)
        raise RepositoryError("Failed to escalate ticket") from e


def add_agent(ticket_id: int, agent_id: int, db: Session):
    """Update the agent assigned to a ticket in the manager queue."""
    try:
        queue = db.query(ManagerQueue).filter(ManagerQueue.ticket_id == ticket_id).first()
        if not queue:
            raise QueueNotFound()
        queue.agent_id = agent_id
        db.commit()
        db.refresh(queue)
        return queue
    except SQLAlchemyError as e:
        db.rollback()
        logger.exception("Failed to update agent for ticket %s in manager queue", ticket_id)
        raise RepositoryError("Failed to update assigned agent") from e


def get_manager_queue(db: Session):
    """All manager queue entries, newest first, with the ticket, customer and agent loaded."""
    try:
        return (
            db.query(ManagerQueue)
            .options(joinedload(ManagerQueue.tickets).options(joinedload(Ticket.users), joinedload(Ticket.assignee)))
            .order_by(ManagerQueue.id.desc())
            .all()
        )
    except SQLAlchemyError as e:
        db.rollback()
        logger.exception("Failed to retrieve manager queue")
        raise RepositoryError("Failed to retrieve manager queue") from e