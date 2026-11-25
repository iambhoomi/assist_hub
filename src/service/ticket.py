"""Business logic for tickets."""

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from src.schemas.ticket import TicketRaise, PriorityChange
from src.models.ticket import StatusEnum, PriorityEnum
from src.models.user import RoleEnum, User

from src.repository import ticket as ticket_repo
from src.service import (
    manager_queue as manager_queue_service,
    agent_queue as agent_queue_service,
    ticket_history as ticket_history_service,
    user as user_service,
    attachment as attachment_service,
    notification as notification_service,
    category as category_service,
)

from src.exceptions.ticket import TicketNotFound, NotAllowed
from src.exceptions.queue import QueueNotFound
from src.exceptions.user import InvalidUser
from src.exceptions.exceptions import RepositoryError, ServiceError
from src.utils.logger import logger


def _role(user) -> str:
    return getattr(user.role, "value", user.role)


def _no(ticket) -> str:
    """The customer's own ticket label, like #1."""
    return f"#{ticket.customer_ticket_no or ticket.id}"


def _agent_no(ticket) -> str:
    return f"#{ticket.agent_ticket_no or ticket.id}"


def _get_agent(agent_id: int, db: Session):
    user = user_service.get_user_by_id(agent_id, db)
    if user is None or _role(user) != RoleEnum.AGENT.value:
        raise InvalidUser("Please choose a valid agent account.")
    return user


def _record(ticket, action: str, previous_status, db: Session, agent_id=None, resolved=False):
    """Adds one history row. Times are stored as UTC and shown as Indian time in the browser."""
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    ticket_history_service.create_ticket_history({
        "ticket_id": ticket.id, "agent_id": agent_id, "customer_id": ticket.customer_id,
        "action_performed": action, "previous_status": previous_status, "current_status": ticket.status,
        "created_at": now, "updated_at": now, "resolved_at": now if resolved else None,
    }, db)


def raise_ticket(ticket_data: TicketRaise, customer_id: int, db: Session, files=None):
    files = files or []
    attachment_service.validate_files(files)
    category, is_new = category_service.resolve_for_ticket(
        ticket_data.category, ticket_data.category_note, customer_id, False, db)
    try:
        ticket = ticket_repo.raise_ticket(ticket_data.description, customer_id, category, db)
        manager_queue_service.add_to_queue(ticket.id, customer_id, db)
        _record(ticket, "Ticket raised by customer", None, db)
        name = ticket.users.name
        notification_service.notify(db, customer_id, f"We received your ticket {_no(ticket)}. An agent will be assigned shortly.", ticket.id)
        notification_service.notify_managers(db, f"New ticket #{ticket.id} ({category}) from {name}", ticket.id)
        if is_new:
            notification_service.notify_managers(db, f"{name} suggested a new category: {category}", ticket.id)
        attachment_service.save_files(ticket.id, files, db)
    except RepositoryError as exc:
        logger.exception("Failed to raise ticket for customer_id=%s", customer_id)
        raise ServiceError("Unable to raise ticket") from exc
    logger.info("Ticket raised: ticket_id=%s customer_id=%s files=%s", ticket.id, customer_id, len(files))
    return ticket


def assign_agent(agent_id: int, ticket_id: int, db: Session):
    agent = _get_agent(agent_id, db)
    try:
        ticket = ticket_repo.assign_agent(agent_id, ticket_id, db)
        manager_queue_service.add_agent(ticket_id, agent_id, db)
        agent_queue_service.add_to_queue(agent_id, ticket_id, StatusEnum.ASSIGNED, db)
        _record(ticket, f"Assigned to agent {agent.name}", StatusEnum.RAISED, db, agent_id=agent_id)
    except RepositoryError as exc:
        logger.exception("Failed to assign agent_id=%s to ticket_id=%s", agent_id, ticket_id)
        raise ServiceError("Unable to assign agent") from exc
    notification_service.notify(db, ticket.customer_id, f"{agent.name} is now working on your ticket {_no(ticket)}.", ticket.id)
    notification_service.notify(db, agent_id, f"Ticket {_agent_no(ticket)} was assigned to you.", ticket.id)
    logger.info("Agent assigned: ticket_id=%s agent_id=%s", ticket_id, agent_id)
    return ticket


def re_assign_agent(agent_id: int, ticket_id: int, db: Session, actor: User | None = None):
    existing = get_ticket_by_id(ticket_id, db)
    if actor is not None and _role(actor) == RoleEnum.AGENT.value and existing.assigned_to != actor.id:
        logger.warning("Re-assign denied: agent_id=%s ticket_id=%s", actor.id, ticket_id)
        raise NotAllowed("This ticket isn't assigned to you.")
    previous_agent_id, previous_status = existing.assigned_to, existing.status
    agent = _get_agent(agent_id, db)
    try:
        ticket = ticket_repo.re_assign_agent(agent_id, ticket_id, db)
        manager_queue_service.add_agent(ticket_id, agent_id, db)
        try:
            agent_queue_service.remove_from_queue(ticket_id, previous_agent_id, db)
        except QueueNotFound:
            logger.warning("No queue entry for ticket_id=%s agent_id=%s", ticket_id, previous_agent_id)
        agent_queue_service.add_to_queue(agent_id, ticket_id, StatusEnum.RE_ASSIGNED, db)
        _record(ticket, f"Re-assigned to agent {agent.name}", previous_status, db, agent_id=agent_id)
    except RepositoryError as exc:
        logger.exception("Failed to re-assign ticket_id=%s to agent_id=%s", ticket_id, agent_id)
        raise ServiceError("Unable to reassign ticket") from exc
    notification_service.notify(db, ticket.customer_id, f"Your ticket {_no(ticket)} was passed to {agent.name}.", ticket.id)
    notification_service.notify(db, agent_id, f"Ticket {_agent_no(ticket)} was re-assigned to you.", ticket.id)
    logger.info("Re-assigned: ticket_id=%s %s -> %s", ticket_id, previous_agent_id, agent_id)
    return ticket


def unassign_agent(ticket_id: int, db: Session):
    """Manager's undo: the ticket goes back to Raised and leaves the agent's queue."""
    existing = get_ticket_by_id(ticket_id, db)
    previous_agent_id, previous_status = existing.assigned_to, existing.status
    try:
        ticket = ticket_repo.unassign_agent(ticket_id, db)
        manager_queue_service.add_agent(ticket_id, None, db)
        try:
            agent_queue_service.remove_from_queue(ticket_id, previous_agent_id, db)
        except QueueNotFound:
            logger.warning("No queue entry for ticket_id=%s agent_id=%s", ticket_id, previous_agent_id)
        _record(ticket, "Unassigned, back in the queue", previous_status, db)
    except RepositoryError as exc:
        logger.exception("Failed to unassign ticket_id=%s", ticket_id)
        raise ServiceError("Unable to unassign ticket") from exc
    notification_service.notify(db, ticket.customer_id, f"Your ticket {_no(ticket)} is back in the queue and will be assigned shortly.", ticket.id)
    notification_service.notify(db, previous_agent_id, f"A ticket was taken off your queue.", ticket.id)
    logger.info("Unassigned: ticket_id=%s previous_agent_id=%s", ticket_id, previous_agent_id)
    return ticket


def get_ticket_by_id(ticket_id: int, db: Session):
    try:
        ticket = ticket_repo.get_ticket_by_id(ticket_id, db)
    except RepositoryError as exc:
        logger.exception("Failed to retrieve ticket_id=%s", ticket_id)
        raise ServiceError("Unable to retrieve ticket") from exc
    if ticket is None:
        raise TicketNotFound()
    return ticket


def get_ticket_for_user(ticket_id: int, user: User, db: Session):
    """Customers see their own tickets, agents the ones assigned to them, managers all."""
    ticket = get_ticket_by_id(ticket_id, db)
    role = _role(user)
    allowed = (
        role == RoleEnum.MANAGER.value
        or (role == RoleEnum.CUSTOMER.value and ticket.customer_id == user.id)
        or (role == RoleEnum.AGENT.value and ticket.assigned_to == user.id)
    )
    if not allowed:
        logger.warning("Access denied: user_id=%s ticket_id=%s", user.id, ticket_id)
        raise NotAllowed("You don't have access to this ticket.")
    return ticket


def get_ticket_detail(ticket_id: int, user: User, db: Session):
    """Returns (ticket, attachments, extra details for the ticket screen)."""
    ticket = get_ticket_for_user(ticket_id, user, db)
    docs = attachment_service.list_documents(ticket.id, db)
    category = category_service.get_category(ticket.category_name, db) if ticket.category_name else None
    team = ticket.assignee.profile.team if ticket.assignee and ticket.assignee.profile else None
    extra = {
        "customer_email": ticket.users.email if ticket.users else None,
        "assignee_team": team,
        "category_note": category.description if category else None,
        "category_pending": bool(category and not category.is_approved),
    }
    return ticket, docs, extra


def get_attachment_url(doc_id: int, user: User, db: Session):
    """Same access rule as the ticket, then a short-lived S3 link."""
    doc = attachment_service.get_document(doc_id, db)
    if doc.ticket_id is None:
        raise TicketNotFound("Attachment not found.")
    get_ticket_for_user(doc.ticket_id, user, db)
    return doc.filename, attachment_service.download_url(doc)


def get_all_tickets(customer_id: int, db: Session):
    try:
        return ticket_repo.get_all_tickets(customer_id, db)
    except RepositoryError as exc:
        raise ServiceError("Unable to retrieve customer tickets") from exc


def find_customers_for_agent(agent_id: int, query: str, db: Session):
    try:
        return ticket_repo.find_customers_for_agent(agent_id, query, db)
    except RepositoryError as exc:
        raise ServiceError("Unable to look up customers") from exc


def change_status(ticket_id: int, status: StatusEnum, agent_id: int, db: Session):
    ticket = get_ticket_by_id(ticket_id, db)
    if ticket.assigned_to != agent_id:
        logger.warning("Status change denied: agent_id=%s ticket_id=%s", agent_id, ticket_id)
        raise NotAllowed("This ticket isn't assigned to you.")
    previous_status = ticket.status
    resolving = status == StatusEnum.RESOLVED
    try:
        ticket = ticket_repo.change_status(ticket_id, status, db)
        agent_queue_service.change_status_queue(ticket_id, status, db)
        _record(ticket, "Ticket resolved" if resolving else f"Status changed to {status.value.replace('_', ' ')}",
                previous_status, db, agent_id=agent_id, resolved=resolving)
    except RepositoryError as exc:
        logger.exception("Failed to change status for ticket_id=%s", ticket_id)
        raise ServiceError("Unable to change ticket status") from exc
    if resolving:
        notification_service.notify(db, ticket.customer_id, f"Your ticket {_no(ticket)} was resolved. Please rate your experience.", ticket.id)
    logger.info("Status changed: ticket_id=%s %s -> %s", ticket_id, previous_status.value, status.value)
    return ticket


def set_category(ticket_id: int, name: str, note: str | None, user: User, db: Session):
    """Agent (own ticket) or manager sets the category. An agent's new category waits for manager approval."""
    ticket = get_ticket_by_id(ticket_id, db)
    role = _role(user)
    if role == RoleEnum.AGENT.value and ticket.assigned_to != user.id:
        raise NotAllowed("This ticket isn't assigned to you.")
    if role not in (RoleEnum.AGENT.value, RoleEnum.MANAGER.value):
        raise NotAllowed()
    is_manager = role == RoleEnum.MANAGER.value
    category, is_new = category_service.resolve_for_ticket(name, note, user.id, is_manager, db)
    previous_status = ticket.status
    try:
        ticket = ticket_repo.set_category(ticket_id, category, db)
        _record(ticket, f"Category set to {category}", previous_status, db,
                agent_id=user.id if not is_manager else ticket.assigned_to)
    except RepositoryError as exc:
        logger.exception("Failed to set category for ticket_id=%s", ticket_id)
        raise ServiceError("Unable to change the category") from exc
    if is_new:
        notification_service.notify_managers(db, f"{user.name} suggested a new category: {category}", ticket.id)
    logger.info("Category set: ticket_id=%s category=%s by user_id=%s", ticket_id, category, user.id)
    return ticket


def _set_priority(ticket_id: int, priority: PriorityEnum, agent_id: int | None, db: Session):
    """agent_id=None means a manager is acting. An agent may only change their own tickets."""
    ticket = get_ticket_by_id(ticket_id, db)
    if agent_id is not None and ticket.assigned_to != agent_id:
        logger.warning("Priority change denied: agent_id=%s ticket_id=%s", agent_id, ticket_id)
        raise NotAllowed("This ticket isn't assigned to you.")
    previous_status = ticket.status
    try:
        ticket = ticket_repo.set_priority(ticket_id, priority, db)
        if priority == PriorityEnum.HIGH:
            manager_queue_service.escalate(ticket_id, db)
        _record(ticket, f"Priority changed to {priority.value}", previous_status, db, agent_id=ticket.assigned_to)
    except RepositoryError as exc:
        logger.exception("Failed to change priority for ticket_id=%s", ticket_id)
        raise ServiceError("Unable to change ticket priority") from exc
    logger.info("Priority changed: ticket_id=%s priority=%s", ticket_id, priority.value)
    return ticket


def escalate(ticket_id: int, priority: PriorityEnum, db: Session):
    """Manager sets priority."""
    return _set_priority(ticket_id, priority, None, db)


def change_priority(ticket_id: int, agent_id: int, priority_data: PriorityChange, db: Session):
    """Agent sets priority on their own ticket."""
    return _set_priority(ticket_id, priority_data.priority, agent_id, db)