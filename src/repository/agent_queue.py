
"""
Database operations for agent ticket queues.
"""

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from src.models.agent_queue import AgentQueue, AgentStatus
from src.models.ticket import StatusEnum
from src.exceptions.exceptions import RepositoryError
from src.exceptions.queue import QueueNotFound
from src.utils.logger import logger
from src.models.ticket import Ticket, StatusEnum

def add_to_queue(
    agent_id: int,
    ticket_id: int,
    status: StatusEnum,
    db: Session,
):
    """Create an agent queue entry for a ticket."""
    try:
        queue = AgentQueue(
            ticket_id=ticket_id,
            agent_id=agent_id,
            ticket_status=status,
            agent_status=AgentStatus.ASSIGNED,
        )

        db.add(queue)
        db.commit()
        db.refresh(queue)

        logger.info(
            "Ticket %s added to agent %s queue",
            ticket_id,
            agent_id,
        )
        return queue

    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception(
            "Failed to add ticket %s to agent %s queue",
            ticket_id,
            agent_id,
        )
        raise RepositoryError("Unable to add ticket to agent queue") from exc


def get_agent_queue_by_id(agent_id: int, db: Session):
    """Retrieve all queue entries belonging to an agent."""
    try:
        return (
            db.query(AgentQueue)
            .filter(AgentQueue.agent_id == agent_id)
            .all()
        )

    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception(
            "Failed to retrieve queue for agent %s",
            agent_id,
        )
        raise RepositoryError("Unable to retrieve agent queue") from exc


def get_agent_queue_by_ticket_id(
    ticket_id: int,
    agent_id: int,
    db: Session,
):
    """Retrieve a specific agent's queue entry for a ticket."""
    try:
        return (
            db.query(AgentQueue)
            .filter(
                AgentQueue.ticket_id == ticket_id,
                AgentQueue.agent_id == agent_id,
            )
            .first()
        )

    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception(
            "Failed to retrieve queue entry for ticket %s and agent %s",
            ticket_id,
            agent_id,
        )
        raise RepositoryError("Unable to retrieve ticket queue entry") from exc


def change_status_queue(
    ticket_id: int,
    status: StatusEnum,
    db: Session,
):
    """
    Update the ticket status in the currently assigned agent's queue.

    The ticket's assigned_to field identifies the active agent.
    """
    try:
        queue = (
            db.query(AgentQueue)
            .join(Ticket, AgentQueue.ticket_id == Ticket.id)
            .filter(
                AgentQueue.ticket_id == ticket_id,
                AgentQueue.agent_id == Ticket.assigned_to,
            )
            .first()
        )

        if queue is None:
            raise QueueNotFound()

        queue.ticket_status = status

        db.commit()
        db.refresh(queue)

        logger.info(
            "Queue status updated for ticket %s to %s",
            ticket_id,
            status.value,
        )
        return queue

    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception(
            "Failed to update queue status for ticket %s",
            ticket_id,
        )
        raise RepositoryError("Unable to update queue status") from exc


def pick_a_ticket_from_queue(
    ticket_id: int,
    agent_id: int,
    db: Session,
):
    """Mark the specified agent's queue entry as actively being worked on."""
    try:
        queue = get_agent_queue_by_ticket_id(
            ticket_id=ticket_id,
            agent_id=agent_id,
            db=db,
        )

        if queue is None:
            raise QueueNotFound()

        queue.agent_status = AgentStatus.WORKING

        db.commit()
        db.refresh(queue)

        logger.info(
            "Agent %s started working on ticket %s",
            agent_id,
            ticket_id,
        )
        return queue

    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception(
            "Failed to mark ticket %s as working for agent %s",
            ticket_id,
            agent_id,
        )
        raise RepositoryError("Unable to pick ticket from queue") from exc


def remove_from_queue(
    ticket_id: int,
    agent_id: int,
    db: Session,
):
    """Remove a ticket from a specific agent's queue."""
    try:
        queue = (
            db.query(AgentQueue)
            .filter(
                AgentQueue.ticket_id == ticket_id,
                AgentQueue.agent_id == agent_id,
            )
            .first()
        )

        if queue is None:
            return None

        db.delete(queue)
        db.commit()

        logger.info(
            "Ticket %s removed from agent %s queue",
            ticket_id,
            agent_id,
        )
        return queue

    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception(
            "Failed to remove ticket %s from agent %s queue",
            ticket_id,
            agent_id,
        )
        raise RepositoryError("Unable to remove ticket from agent queue") from exc
