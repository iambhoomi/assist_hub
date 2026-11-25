from src.repository import rating as rating_repo
from src.service import ticket as ticket_service
from src.models.ticket import StatusEnum
from src.exceptions.exceptions import RepositoryError, ServiceError
from src.exceptions.ticket import NotAllowed, TicketStatusUnResolved, TicketConflict
from src.utils.logger import logger


def add_rating(ticket_id: int, rating_data, customer, db):
    ticket = ticket_service.get_ticket_by_id(ticket_id, db)  # raises TicketNotFound
    if ticket.customer_id != customer.id:
        logger.warning("Rating denied: user_id=%s ticket_id=%s", customer.id, ticket_id)
        raise NotAllowed("You can only rate your own tickets.")
    if ticket.status != StatusEnum.RESOLVED:
        raise TicketStatusUnResolved("You can rate a ticket once it has been resolved.")
    try:
        if rating_repo.get_rating_by_ticket(ticket_id, db):
            raise TicketConflict("You've already rated this ticket.")
        rating = rating_repo.add_rating(ticket_id, rating_data.stars, rating_data.comment, db)
    except RepositoryError as e:
        raise ServiceError("We couldn't save your rating. Please try again.") from e
    logger.info("Rating added: ticket_id=%s stars=%s", ticket_id, rating.stars)
    return rating


def get_all_ratings(db):
    try:
        return rating_repo.get_all_rating(db)
    except RepositoryError as e:
        raise ServiceError("Unable to load ratings") from e