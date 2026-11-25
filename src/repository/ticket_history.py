
"""
Database operations for ticket history.
"""

from sqlalchemy import asc
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.models.ticket_history import TicketHistory
from src.models.ticket import Ticket
from src.exceptions.exceptions import RepositoryError
from src.utils.logger import logger


def create_ticket_history(data: dict, db: Session):
    """
    Create and persist a new ticket history record.

    Each ticket event creates a separate history record to preserve
    the audit trail.
    """
    try:
        history = TicketHistory(
            ticket_id=data["ticket_id"],
            customer_id=data["customer_id"],
            action_performed=data["action_performed"],
            current_status=data.get("current_status"),
            created_at=data["created_at"],
            updated_at=data.get("updated_at"),
            agent_id=data.get("agent_id"),
            previous_status=data.get("previous_status"),
            resolved_at=data.get("resolved_at"),
        )

        db.add(history)
        db.commit()
        db.refresh(history)

        return history

    except SQLAlchemyError as exc:
        db.rollback()

        logger.exception(
            "Database error while creating ticket history"
        )

        raise RepositoryError(
            "Failed to create ticket history"
        ) from exc


def get_last_ticket_history_by_id(ticket_id: int, db: Session):
    """
    Retrieve the latest history record for a ticket.
    """
    try:
        return (
            db.query(TicketHistory)
            .filter(TicketHistory.ticket_id == ticket_id)
            .order_by(TicketHistory.id.desc())
            .first()
        )

    except SQLAlchemyError as exc:
        logger.exception(
            "Database error while retrieving latest ticket history"
        )

        raise RepositoryError(
            "Failed to retrieve latest ticket history"
        ) from exc


def get_ticket_history(
    ticket_id: int,
    db: Session,
):
    """
    Retrieve all history records for a ticket in chronological order.

    No agent-specific filter is applied here because an authorized
    agent must be able to see the complete history of the assigned ticket.
    """
    try:
        return (
            db.query(TicketHistory)
            .filter(TicketHistory.ticket_id == ticket_id)
            .order_by(
                asc(TicketHistory.created_at),
                asc(TicketHistory.id),
            )
            .all()
        )

    except SQLAlchemyError as exc:
        logger.exception(
            "Database error while retrieving ticket history"
        )

        raise RepositoryError(
            "Failed to retrieve ticket history"
        ) from exc


def get_customer_history(
    customer_id: int,
    db: Session,
    agent_id: int | None = None,
):
    """
    Retrieve a customer's ticket history.

    When agent_id is provided, only history belonging to tickets
    currently assigned to that agent is returned.
    """
    try:
        query = (
            db.query(TicketHistory)
            .join(
                Ticket,
                Ticket.id == TicketHistory.ticket_id,
            )
            .filter(Ticket.customer_id == customer_id)
        )

        if agent_id is not None:
            query = query.filter(Ticket.assigned_to == agent_id)

        return (
            query
            .order_by(
                asc(TicketHistory.created_at),
                asc(TicketHistory.id),
            )
            .all()
        )

    except SQLAlchemyError as exc:
        logger.exception(
            "Database error while retrieving customer history"
        )

        raise RepositoryError(
            "Failed to retrieve customer history"
        ) from exc
