from src.service import ticket as ticket_service
from src.exceptions.ticket import TransitionNotAllowed,TicketNotFound,TicketResolved
from src.exceptions.exceptions import ServiceError
from fastapi import HTTPException
from src.exceptions.user import UserNotFound,InvalidUser

def raise_ticket(ticket_data,db):
    try:
        return ticket_service.raise_ticket(ticket_data,db)
    except TicketNotFound:
        raise HTTPException(status_code=400,detail="Cant raise a ticket")
    except ServiceError as e:
        raise HTTPException(status_code=400,detail=str(e))
    
def assign_agent(agent_id:int,ticket_id:int,db):
    try:
        return ticket_service.assign_agent(agent_id,ticket_id,db)
    except TicketNotFound:
        raise HTTPException(status_code=400,detail="Can't find a ticket")
    except UserNotFound:
        raise HTTPException(status_code=400,detail="Couldn't found user")
    except ServiceError as e:
        raise HTTPException(status_code=400,detail=str(e))
    
def change_status(ticket_id,status,db):
    try:
        return ticket_service.change_status(ticket_id,status,db)
    
    except TransitionNotAllowed:
        raise HTTPException(status_code=400,detail="Invalid transition state")
    except TicketResolved:
        raise HTTPException(status_code=400,detail="can't change status as ticket already resolved")

    except TicketNotFound:
        raise HTTPException(status_code=400,detail="Can't find a ticket")

    except ServiceError as e:
        raise HTTPException(status_code=400,detail=str(e))
    

def escalate(ticket_id:int,priority,db):
    try:
        return ticket_service.escalate(ticket_id,priority,db)
    except TicketNotFound:
        raise HTTPException(status_code=400,detail="Can't find a ticket")
    except ServiceError as e:
        raise HTTPException(status_code=400,detail=str(e))
    
def get_all_tickets(customer_id:int,db):
    try:
        return ticket_service.get_all_tickets(customer_id,db)
    except TicketNotFound:
        raise HTTPException(status_code=400,detail="Can't find a ticket")
    except InvalidUser:
        raise HTTPException(status_code=400,detail="Not allowed")
    except ServiceError as e:
        raise HTTPException(status_code=400,detail=str(e))
    
    