from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from src.controllers import ticket_history as ticket_history_controller
from src.db.session import get_db
from src.authentication.auth import require_role
from src.models.user import User

router = APIRouter(tags=["ticket_history"])

@router.get("/get_ticket_history/{ticket_id}")
def get_ticket_history(ticket_id:int,user_id:int,db:Session=Depends(get_db),current_user:User= Depends(require_role(["manager","customer","agent"]))):
    """Get API to get ticket history"""
    ticket = ticket_history_controller.get_ticket_history(ticket_id,user_id,db)
    return ticket

@router.get("/get_customer_history/{customer_id}")
def get_customer_history(customer_id:int,db:Session=Depends(get_db),current_user:User= Depends(require_role(["customer","manager","agent"]))):
    """Get API for customers to get their history"""
    tickets = ticket_history_controller.get_customer_history(customer_id,db)
    return tickets




