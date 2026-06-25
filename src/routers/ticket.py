from fastapi import APIRouter,Depends
from src.schemas.ticket import TicketRaise 
from sqlalchemy.orm import Session
from src.db.session import get_db
from src.schemas.ticket import RaiseResponse
from src.models.ticket import StatusEnum,PriorityEnum
from src.controllers import ticket as ticket_controller
from src.schemas.base_response import BaseResponse

router = APIRouter(tags=["tickets"])

@router.post("/raise_ticket",response_model=RaiseResponse)
def raise_ticket(ticket_data : TicketRaise,db:Session=Depends(get_db)):
    res = ticket_controller.raise_ticket(ticket_data,db)
    return{
        "status":"success",
        "message":"Ticket raised successfully",
        "ticket_id":res.get("ticket_id"),
        "mail_response":res.get("mail_response")
    }

@router.post("/assign_agent")
def assign_agent(agent_id:int,ticket_id:int,db:Session=Depends(get_db)):
    res = ticket_controller.assign_agent(agent_id,ticket_id,db)
    return{
        "status":"success",
        "message":"Agent assigned successfully",
        "ticket_id":res.get("ticket_id"),
        "mail_response":res.get("mail_response")
    }

@router.post("/change_status/{ticket_id}")
def change_status(ticket_id,status:StatusEnum,db:Session=Depends(get_db)):
    ticket = ticket_controller.change_status(ticket_id,status,db)
    print(ticket)

    return{
        "status":"success",
        "message":"status changed sucessfully!",
        "updated_status":ticket.status
    }

@router.post("/escalate/{ticket_id}",response_model=BaseResponse)
def escalate(ticket_id:int,priority:PriorityEnum,db:Session=Depends(get_db)):
    ticket = ticket_controller.escalate(ticket_id,priority,db)
    return {
        "status":"success",
        "message":"Priority changed successfully"
    }

@router.get("/get_all_tickets/{customer_id}")
def get_all_tickets(customer_id:int,db:Session=Depends(get_db)):
    tickets = ticket_controller.get_all_tickets(customer_id,db)
    return tickets

# @router.post("/ticket_rating/{ticket_id}")


