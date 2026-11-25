
from sqlalchemy.orm import Session

from src.repository import manager_queue as manager_queue_repo
from src.exceptions.exceptions import RepositoryError, ServiceError
from src.utils.logger import logger


def add_to_queue(ticket_id: int, customer_id: int, db: Session):
    """Add a newly raised ticket to the manager queue."""
    try:
        return manager_queue_repo.add_to_queue(
            ticket_id=ticket_id,
            customer_id=customer_id,
            db=db
        )
    except RepositoryError as e:
        logger.exception(
            "Service failed to add ticket %s to manager queue",
            ticket_id
        )
        raise ServiceError("Unable to add ticket to manager queue") from e


def escalate(ticket_id: int, db: Session):
    """Mark a ticket as escalated in the manager queue."""
    try:
        return manager_queue_repo.escalate(
            ticket_id=ticket_id,
            db=db
        )
    except RepositoryError as e:
        logger.exception(
            "Service failed to escalate ticket %s",
            ticket_id
        )
        raise ServiceError("Unable to escalate ticket") from e


def add_agent(ticket_id: int, agent_id: int, db: Session):
    """Update the assigned agent in the manager queue."""
    try:
        return manager_queue_repo.add_agent(
            ticket_id=ticket_id,
            agent_id=agent_id,
            db=db
        )
    except RepositoryError as e:
        logger.exception(
            "Service failed to update agent for ticket %s",
            ticket_id
        )
        raise ServiceError("Unable to update assigned agent") from e


def get_manager_queue(db: Session):
    """Retrieve all manager queue entries."""
    try:
        return manager_queue_repo.get_manager_queue(db)
    except RepositoryError as e:
        logger.exception("Service failed to retrieve manager queue")
        raise ServiceError("Unable to retrieve manager queue") from e
