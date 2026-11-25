"""Database operations for tickets."""

from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import SQLAlchemyError

from src.models.ticket import Ticket, StatusEnum, PriorityEnum
from src.models.ticket_history import TicketHistory
from src.models.user import User
from src.exceptions.exceptions import RepositoryError
from src.exceptions.ticket import TicketNotFound, TicketResolved, TransitionNotAllowed, TicketConflict
from src.utils.logger import logger

# What an agent may do to a ticket they own. RE_ASSIGNED is only set by a re-assign.
_AGENT_TRANSITIONS = {
    StatusEnum.ASSIGNED: [StatusEnum.IN_PROGRESS, StatusEnum.STUCK, StatusEnum.RESOLVED],
    StatusEnum.RE_ASSIGNED: [StatusEnum.IN_PROGRESS, StatusEnum.STUCK, StatusEnum.RESOLVED],
    StatusEnum.IN_PROGRESS: [StatusEnum.STUCK, StatusEnum.RESOLVED],
    StatusEnum.STUCK: [StatusEnum.IN_PROGRESS, StatusEnum.RESOLVED],
}


def _label(status: StatusEnum) -> str:
    return status.value.replace("_", " ")


def _lock(ticket_id: int, db: Session):
    """Fetch the row with a lock so two changes can't collide."""
    return db.query(Ticket).filter(Ticket.id == ticket_id).with_for_update().first()


def _abort(db: Session, exc: Exception) -> Exception:
    """Release the lock before raising a business-rule error."""
    db.rollback()
    return exc


def _next_agent_no(agent_id: int, db: Session) -> int:
    """How many tickets this agent has ever been given, plus one."""
    count = (
        db.query(func.count(TicketHistory.id))
        .filter(TicketHistory.agent_id == agent_id,
                or_(TicketHistory.action_performed.like("Assigned to%"),
                    TicketHistory.action_performed.like("Re-assigned to%")))
        .scalar()
    )
    return (count or 0) + 1


def raise_ticket(description: str, customer_id: int, category_name: str, db: Session):
    try:
        number = db.query(func.count(Ticket.id)).filter(Ticket.customer_id == customer_id).scalar() + 1
        ticket = Ticket(description=description, status=StatusEnum.RAISED, customer_id=customer_id,
                        priority=PriorityEnum.LOW, category_name=category_name, customer_ticket_no=number)
        db.add(ticket)
        db.commit()
        db.refresh(ticket)
        return ticket
    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("DB error creating ticket for customer_id=%s", customer_id)
        raise RepositoryError("Unable to create ticket") from exc


def assign_agent(agent_id: int, ticket_id: int, db: Session):
    try:
        ticket = _lock(ticket_id, db)
        if ticket is None:
            raise _abort(db, TicketNotFound())
        if ticket.status != StatusEnum.RAISED or ticket.assigned_to is not None:
            raise _abort(db, TicketConflict("This ticket is already assigned. Use re-assign to move it to another agent."))
        ticket.assigned_to = agent_id
        ticket.agent_ticket_no = _next_agent_no(agent_id, db)
        ticket.status = StatusEnum.ASSIGNED
        db.commit()
        db.refresh(ticket)
        return ticket
    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("DB error assigning agent_id=%s to ticket_id=%s", agent_id, ticket_id)
        raise RepositoryError("Unable to assign agent to ticket") from exc


def re_assign_agent(agent_id: int, ticket_id: int, db: Session):
    try:
        ticket = _lock(ticket_id, db)
        if ticket is None:
            raise _abort(db, TicketNotFound())
        if ticket.status == StatusEnum.RESOLVED:
            raise _abort(db, TicketResolved("This ticket is resolved, so it can't be re-assigned."))
        if ticket.assigned_to is None:
            raise _abort(db, TicketConflict("This ticket hasn't been assigned yet. Assign it first."))
        if ticket.assigned_to == agent_id:
            raise _abort(db, TicketConflict("This ticket is already assigned to that agent."))
        ticket.assigned_to = agent_id
        ticket.agent_ticket_no = _next_agent_no(agent_id, db)
        ticket.status = StatusEnum.RE_ASSIGNED
        db.commit()
        db.refresh(ticket)
        return ticket
    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("DB error re-assigning ticket_id=%s to agent_id=%s", ticket_id, agent_id)
        raise RepositoryError("Unable to reassign ticket") from exc


def unassign_agent(ticket_id: int, db: Session):
    try:
        ticket = _lock(ticket_id, db)
        if ticket is None:
            raise _abort(db, TicketNotFound())
        if ticket.status == StatusEnum.RESOLVED:
            raise _abort(db, TicketResolved("This ticket is resolved, so it can't be unassigned."))
        if ticket.assigned_to is None:
            raise _abort(db, TicketConflict("This ticket isn't assigned to anyone."))
        ticket.assigned_to = None
        ticket.agent_ticket_no = None
        ticket.status = StatusEnum.RAISED
        db.commit()
        db.refresh(ticket)
        return ticket
    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("DB error unassigning ticket_id=%s", ticket_id)
        raise RepositoryError("Unable to unassign ticket") from exc


def get_ticket_by_id(ticket_id: int, db: Session):
    try:
        return (db.query(Ticket).options(joinedload(Ticket.users), joinedload(Ticket.assignee))
                .filter(Ticket.id == ticket_id).first())
    except SQLAlchemyError as exc:
        logger.exception("DB error retrieving ticket_id=%s", ticket_id)
        raise RepositoryError("Unable to retrieve ticket") from exc


def change_status(ticket_id: int, status: StatusEnum, db: Session):
    try:
        ticket = _lock(ticket_id, db)
        if ticket is None:
            raise _abort(db, TicketNotFound())
        if ticket.status == StatusEnum.RESOLVED:
            raise _abort(db, TicketResolved("This ticket is already resolved, so its status can't be changed."))
        permitted = _AGENT_TRANSITIONS.get(ticket.status, [])
        if status not in permitted:
            options = ", ".join(_label(s) for s in permitted) or "nothing"
            raise _abort(db, TransitionNotAllowed(
                f"A ticket that is {_label(ticket.status)} can't be moved to {_label(status)}. From here you can move it to: {options}."))
        ticket.status = status
        db.commit()
        db.refresh(ticket)
        return ticket
    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("DB error changing status for ticket_id=%s", ticket_id)
        raise RepositoryError("Unable to change ticket status") from exc


def set_priority(ticket_id: int, priority: PriorityEnum, db: Session):
    try:
        ticket = _lock(ticket_id, db)
        if ticket is None:
            raise _abort(db, TicketNotFound())
        if ticket.status == StatusEnum.RESOLVED:
            raise _abort(db, TicketResolved("This ticket is resolved, so its priority can't be changed."))
        if ticket.priority == priority:
            raise _abort(db, TicketConflict(f"The priority is already {priority.value}."))
        ticket.priority = priority
        db.commit()
        db.refresh(ticket)
        return ticket
    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("DB error setting priority for ticket_id=%s", ticket_id)
        raise RepositoryError("Unable to change ticket priority") from exc


def set_category(ticket_id: int, category_name: str, db: Session):
    try:
        ticket = _lock(ticket_id, db)
        if ticket is None:
            raise _abort(db, TicketNotFound())
        if ticket.status == StatusEnum.RESOLVED:
            raise _abort(db, TicketResolved("This ticket is resolved, so its category can't be changed."))
        if (ticket.category_name or "").lower() == category_name.lower():
            raise _abort(db, TicketConflict(f"The category is already {ticket.category_name}."))
        ticket.category_name = category_name
        db.commit()
        db.refresh(ticket)
        return ticket
    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("DB error setting category for ticket_id=%s", ticket_id)
        raise RepositoryError("Unable to change the category") from exc


def get_all_tickets(customer_id: int, db: Session):
    try:
        return (db.query(Ticket).options(joinedload(Ticket.users), joinedload(Ticket.assignee))
                .filter(Ticket.customer_id == customer_id).order_by(Ticket.id.desc()).all())
    except SQLAlchemyError as exc:
        logger.exception("DB error retrieving tickets for customer_id=%s", customer_id)
        raise RepositoryError("Unable to retrieve customer tickets") from exc


def find_customers_for_agent(agent_id: int, query: str, db: Session):
    """Customers (by name or email) who have a ticket assigned to this agent."""
    try:
        like = f"%{query.strip().lower()}%"
        return (db.query(User).join(Ticket, Ticket.customer_id == User.id)
                .filter(Ticket.assigned_to == agent_id,
                        or_(func.lower(User.name).like(like), func.lower(User.email).like(like)))
                .distinct().limit(5).all())
    except SQLAlchemyError as exc:
        logger.exception("DB error finding customers for agent_id=%s", agent_id)
        raise RepositoryError("Unable to look up customers") from exc