class TicketError(Exception):
    """Base exception for ticket-related errors."""


class TransitionNotAllowed(TicketError):
    pass


class TicketNotFound(TicketError):
    pass


class TicketResolved(TicketError):
    pass


class TicketStatusUnResolved(TicketError):
    pass


class NotAllowed(TicketError):
    pass


class NoTicketHistoryFound(TicketError):
    pass


class QueueNotFound(TicketError):
    pass


class NotAssigned(TicketError):
    pass

class TicketConflict(TicketError):
    """Action conflicts with the ticket's current state."""


class InvalidAttachment(TicketError):
    pass

class InvalidCategory(TicketError): 
    pass