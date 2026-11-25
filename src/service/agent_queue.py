"""Business logic for agent queues."""

from sqlalchemy.orm import Session

from src.repository import agent_queue as agent_queue_repo
from src.models.ticket import StatusEnum
from src.exceptions.exceptions import RepositoryError, ServiceError
from src.exceptions.queue import QueueNotFound, NotAssigned
from src.exceptions.ticket import TicketConflict
from src.utils.logger import logger


def add_to_queue(agent_id: int, ticket_id: int, status: StatusEnum, db: Session):
    try:
        return agent_queue_repo.add_to_queue(agent_id=agent_id, ticket_id=ticket_id, status=status, db=db)
    except RepositoryError as exc:
        logger.exception("Failed to add ticket_id=%s to agent_id=%s queue", ticket_id, agent_id)
        raise ServiceError("Unable to add ticket to agent queue") from exc


def get_agent_queue(agent_id: int, db: Session):
    """The router already guarantees the caller is an agent, so this just loads their rows."""
    try:
        return agent_queue_repo.get_agent_queue_by_id(agent_id, db)
    except RepositoryError as exc:
        raise ServiceError("Unable to retrieve your queue") from exc


def change_status_queue(ticket_id: int, status: StatusEnum, db: Session):
    try:
        return agent_queue_repo.change_status_queue(ticket_id=ticket_id, status=status, db=db)
    except RepositoryError as exc:
        logger.exception("Failed to update queue status for ticket_id=%s", ticket_id)
        raise ServiceError("Unable to update agent queue status") from exc


def pick_a_ticket_from_queue(agent_id: int, ticket_id: int, db: Session):
    """Agent starts working on one of their assigned tickets."""
    # local import: the ticket service also imports this module
    from src.service import ticket as ticket_service

    ticket = ticket_service.get_ticket_by_id(ticket_id, db)
    if ticket.assigned_to != agent_id:
        raise NotAssigned("This ticket isn't assigned to you.")
    if ticket.status == StatusEnum.IN_PROGRESS:
        raise TicketConflict("You're already working on this ticket.")
    try:
        if agent_queue_repo.get_agent_queue_by_ticket_id(ticket_id=ticket_id, agent_id=agent_id, db=db) is None:
            raise QueueNotFound()
        # validates the transition, updates the queue status, writes history
        ticket_service.change_status(ticket_id, StatusEnum.IN_PROGRESS, agent_id, db)
        return agent_queue_repo.pick_a_ticket_from_queue(ticket_id=ticket_id, agent_id=agent_id, db=db)
    except RepositoryError as exc:
        logger.exception("Failed to pick ticket_id=%s for agent_id=%s", ticket_id, agent_id)
        raise ServiceError("Unable to pick this ticket") from exc


def remove_from_queue(ticket_id: int, agent_id: int, db: Session):
    try:
        queue = agent_queue_repo.remove_from_queue(ticket_id=ticket_id, agent_id=agent_id, db=db)
    except RepositoryError as exc:
        logger.exception("Failed to remove ticket_id=%s from agent_id=%s queue", ticket_id, agent_id)
        raise ServiceError("Unable to remove ticket from agent queue") from exc
    if queue is None:
        raise QueueNotFound()
    return queue