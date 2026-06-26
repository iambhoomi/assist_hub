from src.exceptions.exceptions import ServiceError,RepositoryError
from fastapi import HTTPException,status
from src.exceptions.ticket import TicketNotFound,TicketStatusUnResolved
from src.service import ticket as ticket_service
from src.repository import rating as rating_repo
from src.models.ticket import StatusEnum

def add_rating(ticket_id:int,rating_data,db):
    try:
        ticket = ticket_service.get_ticket_by_id(ticket_id,db)
        if not ticket:
            raise TicketNotFound()
        if ticket.status != StatusEnum.RESOLVED:
            raise TicketStatusUnResolved()
        return rating_repo.add_rating(ticket_id,rating_data,db)
    except RepositoryError as e:
        raise ServiceError(f"Could't add rating as {str(e)}")

def get_all_ratings(db):
    try:
        ratings = rating_repo.get_all_rating(db)
        return ratings
    except RepositoryError as e:
        raise ServiceError(f"Could't fetch ratings as {str(e)}")
    