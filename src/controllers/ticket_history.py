from src.service import ticket_history as ticket_history_service
from src.exceptions.exceptions import ServiceError
from fastapi import HTTPException,status
from src.exceptions.ticket import TicketNotFound

def get_ticket_history(ticket_id:int,user_id:int,db):
    try:
        return ticket_history_service.get_ticket_history(ticket_id,user_id,db)
    except ServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e))
    
def get_customer_history(customer_id:int,db):
    try:
        return ticket_history_service.get_customer_history(customer_id,db)
    except TicketNotFound:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="No ticket exists for this customer")
    except ServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e))

