from fastapi import APIRouter,Depends
from src.schemas.ticket import TicketRaise 
from sqlalchemy.orm import Session
from src.service import ticket as ticket_service
from src.db.session import get_db
from src.schemas.ticket import RaiseResponse
from src.models.ticket import StatusEnum,PriorityEnum

router = APIRouter(tags=["tickets"])

@router.post("/raise_ticket",response_model=RaiseResponse)
def raise_ticket(ticket_data : TicketRaise,db:Session=Depends(get_db)):
    res = ticket_service.raise_ticket(ticket_data,db)
    return{
        "status":"success",
        "message":"Ticket raised successfully",
        "ticket_id":res.get("ticket_id"),
        "mail_response":res.get("mail_response")
    }
@router.post("/assign_agent")
def assign_agent(agent_id:int,ticket_id:int,db:Session=Depends(get_db)):
    res = ticket_service.assign_agent(agent_id,ticket_id,db)
    return{
        "status":"success",
        "message":"Agent assigned successfully",
        "ticket_id":res.get("ticket_id"),
        "mail_response":res.get("mail_response")
    }

@router.post("/change_status/{ticket_id}")
def change_status(ticket_id,status:StatusEnum,db:Session=Depends(get_db)):
    ticket = ticket_service.change_status(ticket_id,status,db)
    return{
        "status":"success",
        "message":"status changed sucessfully!",
        "updated_status":ticket
    }

@router.post("/escalate/{ticket_id}")
def escalate(ticket_id:int,priority:PriorityEnum,db:Session=Depends(get_db)):
    ticket =ticket_service.escalate(ticket_id,priority,db)
    return ticket

@router.get("/get_all_tickets/{customer_id}")
def get_all_tickets(customer_id:int,db:Session=Depends(get_db)):
    tickets = ticket_service.get_all_tickets(customer_id,db)
    return tickets


