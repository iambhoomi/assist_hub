from sqlalchemy.orm import Session

from src.repository import chat as chat_repo
from src.service import ticket as ticket_service
from src.schemas.chat import MessageOut
from src.models.ticket import StatusEnum
from src.models.user import RoleEnum
from src.exceptions.exceptions import RepositoryError, ServiceError
from src.exceptions.ticket import NotAllowed, TicketResolved, TicketConflict
from src.utils.logger import logger


def get_messages(ticket_id: int, user, db: Session) -> list[MessageOut]:
    """Customer: own ticket, agent: assigned, manager: any. The full history is always returned."""
    ticket = ticket_service.get_ticket_for_user(ticket_id, user, db)
    try:
        rows = chat_repo.get_messages(ticket_id, db)
        ids = {int(r.sender) for r in rows if r.sender and r.sender.isdigit()}
        names = chat_repo.get_names(ids, db)
    except RepositoryError as e:
        raise ServiceError("Unable to load the conversation") from e
    return [MessageOut.from_row(r, ticket, names) for r in rows]


def send_message(ticket_id: int, text: str, user, db: Session):
    ticket = ticket_service.get_ticket_for_user(ticket_id, user, db)
    role = getattr(user.role, "value", user.role)
    if role == RoleEnum.MANAGER.value:
        raise NotAllowed("Managers can read this conversation, but replies come from the customer and the assigned agent.")
    if ticket.status == StatusEnum.RESOLVED:
        raise TicketResolved("This ticket is resolved, so it can't take new messages. If the problem is back, please raise a new ticket.")
    if ticket.assigned_to is None:
        raise TicketConflict("No agent is on this ticket yet. You'll be able to chat as soon as one is assigned.")
    try:
        row = chat_repo.add_message(ticket_id, user.id, text, db)
    except RepositoryError as e:
        raise ServiceError("Your message couldn't be sent. Please try again.") from e
    logger.info("Message sent: ticket_id=%s user_id=%s", ticket_id, user.id)
    return MessageOut.from_row(row, ticket, {user.id: user.name}), ticket