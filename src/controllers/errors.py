from fastapi import HTTPException

from src.exceptions.exceptions import ServiceError
from src.exceptions.ticket import (
    TicketError, TicketNotFound, NotAllowed, TicketResolved, TransitionNotAllowed,
    TicketConflict, InvalidAttachment, InvalidCategory, TicketStatusUnResolved,
)
from src.exceptions.queue import QueueNotFound, NotAssigned
from src.exceptions.user import UserError, UserNotFound, InvalidUser, UserAlreadyExists

# The errors our services raise on purpose. Anything else is a real bug and becomes a 500.
HANDLED = (TicketError, UserError, ServiceError, QueueNotFound, NotAssigned)

# (error, HTTP status, message used when the error has none of its own)
ERRORS = [
    (TicketNotFound, 404, "Ticket not found."),
    (UserNotFound, 404, "User not found."),
    (QueueNotFound, 404, "That ticket isn't in the queue."),
    (UserAlreadyExists, 409, "An account with this email already exists."),
    (InvalidUser, 400, "That isn't a valid account for this action."),
    (InvalidAttachment, 400, "One of the attached files isn't valid."),
    (InvalidCategory, 400, "That category isn't valid."),
    (NotAllowed, 403, "You don't have access to this."),
    (NotAssigned, 403, "This ticket isn't assigned to you."),
    (TicketStatusUnResolved, 409, "You can do this once the ticket is resolved."),
    (TicketResolved, 409, "This ticket is already resolved."),
    (TransitionNotAllowed, 409, "That status change isn't allowed right now."),
    (TicketConflict, 409, "That action conflicts with the ticket's current state."),
    (ServiceError, 500, "Something went wrong on our side. Please try again."),
]


def to_http(e: Exception) -> HTTPException:
    for error_type, code, default in ERRORS:
        if isinstance(e, error_type):
            return HTTPException(status_code=code, detail=str(e) or default)
    return HTTPException(status_code=400, detail=str(e) or "Request could not be completed.")