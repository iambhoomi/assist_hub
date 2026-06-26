from src.service import rating as rating_service
from src.exceptions.exceptions import ServiceError
from fastapi import HTTPException,status
from src.exceptions.ticket import TicketNotFound,TicketStatusUnResolved
from sqlalchemy.orm import Session

def add_rating(ticket_id:int,rating_data,db):
    try:
        return rating_service.add_rating(ticket_id,rating_data,db)
    except TicketStatusUnResolved:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Ticket status is not resolved")
    except TicketNotFound:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="No ticket exists for this ticket id")
    except ServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e))

def get_all_ratings(db:Session):
    try:
        return rating_service.get_all_ratings(db)
    except ServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e))
