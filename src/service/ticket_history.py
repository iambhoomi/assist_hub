
"""
Business logic for ticket history operations.
"""

from sqlalchemy.orm import Session

from src.models.user import User
from src.repository import ticket_history as ticket_history_repo
from src.repository import ticket as ticket_repo
from src.repository import user as user_repo

from src.exceptions.exceptions import RepositoryError, ServiceError
from src.exceptions.ticket import TicketNotFound, NotAllowed
from src.exceptions.user import UserNotFound

from src.utils.logger import logger


def _get_role_value(user: User) -> str:
    """
    Return the normalized role value of a user.

    Supports SQLAlchemy Enum and string-based role values.
    """
    return getattr(user.role, "value", user.role)


def create_ticket_history(data: dict, db: Session):
    """
    Create a new ticket history record.

    This function is used by other services when a ticket event occurs.
    """
    try:
        return ticket_history_repo.create_ticket_history(data, db)

    except RepositoryError as exc:
        logger.exception("Failed to create ticket history")
        raise ServiceError("Unable to create ticket history") from exc


def get_ticket_history_by_id(ticket_id: int, db: Session):
    """
    Retrieve the most recent history record for a ticket.
    """
    try:
        return ticket_history_repo.get_last_ticket_history_by_id(
            ticket_id,
            db,
        )

    except RepositoryError as exc:
        logger.exception(
            "Failed to retrieve latest ticket history for ticket_id=%s",
            ticket_id,
        )
        raise ServiceError("Unable to retrieve ticket history") from exc


def get_ticket_history(
    ticket_id: int,
    current_user: User,
    db: Session,
):
    """
    Retrieve the complete history of a ticket after checking access.

    Customers can access their own tickets, agents can access tickets
    currently assigned to them, and managers can access all tickets.
    Historical events are not filtered by the agent who performed them.
    """
    try:
        ticket = ticket_repo.get_ticket_by_id(ticket_id, db)

        if ticket is None:
            raise TicketNotFound()

        role = _get_role_value(current_user)

        if role == "manager":
            pass

        elif role == "customer":
            if ticket.customer_id != current_user.id:
                raise NotAllowed()

        elif role == "agent":
            if ticket.assigned_to != current_user.id:
                raise NotAllowed()

        else:
            raise NotAllowed()

        return ticket_history_repo.get_ticket_history(
            ticket_id=ticket_id,
            db=db,
        )

    except (TicketNotFound, NotAllowed):
        raise

    except RepositoryError as exc:
        logger.exception(
            "Failed to retrieve ticket history for ticket_id=%s",
            ticket_id,
        )
        raise ServiceError("Unable to retrieve ticket history") from exc


def get_customer_history(
    customer_id: int,
    current_user: User,
    db: Session,
):
    """
    Retrieve a customer's ticket history according to the user's role.

    Customers can see their own history, managers can see any customer's
    history, and agents can see history associated with their currently
    assigned tickets.
    """
    try:
        customer = user_repo.get_user_by_id(customer_id, db)

        if customer is None:
            raise UserNotFound()

        # Only customer accounts can be requested as customer history.
        if _get_role_value(customer) != "customer":
            raise UserNotFound()

        role = _get_role_value(current_user)

        if role == "manager":
            agent_id = None

        elif role == "customer":
            if current_user.id != customer_id:
                raise NotAllowed()

            agent_id = None

        elif role == "agent":
            agent_id = current_user.id

        else:
            raise NotAllowed()

        return ticket_history_repo.get_customer_history(
            customer_id=customer_id,
            db=db,
            agent_id=agent_id,
        )

    except (UserNotFound, NotAllowed):
        raise

    except RepositoryError as exc:
        logger.exception(
            "Failed to retrieve customer history for customer_id=%s",
            customer_id,
        )
        raise ServiceError("Unable to retrieve customer history") from exc
