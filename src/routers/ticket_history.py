from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from src.controllers import ticket_history as ticket_history_controller
from src.db.session import get_db

router = APIRouter(tags=["ticket_history"])

@router.get("/get_ticket_history/{ticket_id}")
def get_ticket_history(ticket_id:int,db:Session=Depends(get_db)):
    ticket = ticket_history_controller.get_ticket_history(ticket_id,db)
    return ticket

@router.get("/get_customer_history/{customer_id}")
def get_customer_history(customer_id:int,db:Session=Depends(get_db)):
    tickets = ticket_history_controller.get_customer_history(customer_id,db)
    return tickets




