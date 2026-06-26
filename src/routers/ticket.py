from fastapi import APIRouter,Depends
from src.schemas.ticket import TicketRaise,PriorityChange
from sqlalchemy.orm import Session
from src.db.session import get_db
from src.schemas.ticket import RaiseResponse
from src.models.ticket import StatusEnum,PriorityEnum
from src.controllers import ticket as ticket_controller
from src.schemas.base_response import BaseResponse
from src.authentication.auth import require_role
from src.models.user import User

router = APIRouter(tags=["tickets"])

@router.post("/raise_ticket",response_model=RaiseResponse)
def raise_ticket(ticket_data : TicketRaise,db:Session=Depends(get_db),current_user:User= Depends(require_role(["customer"]))):
    """Post API for customers to raise a ticket"""
    customer_id = current_user.id
    res = ticket_controller.raise_ticket(ticket_data,customer_id,db)
    return{
        "status":"success",
        "message":"Ticket raised successfully",
        "ticket_id":res.get("ticket_id"),
        "mail_response":res.get("mail_response")
    }

@router.post("/assign_agent")
def assign_agent(agent_id:int,ticket_id:int,db:Session=Depends(get_db),current_user:User= Depends(require_role(["manager"]))):
    """Post API for managers to assign agents"""
    res = ticket_controller.assign_agent(agent_id,ticket_id,db)
    return{
        "status":"success",
        "message":"Agent assigned successfully",
        "ticket_id":res.get("ticket_id"),
        "mail_response":res.get("mail_response")
    }
@router.post("/re_assign_agent")
def re_assign_agent(agent_id:int,ticket_id:int,db:Session=Depends(get_db),current_user:User= Depends(require_role(["manager"]))):
    """Post API for managers to re-assign agents"""
    res = ticket_controller.re_assign_agent(agent_id,ticket_id,db)
    return{
        "status":"success",
        "message":"Re-assignment done successfully",
        "ticket_id":res.get("ticket_id"),
        "mail_response":res.get("mail_response")
    }

@router.post("/change_status/{ticket_id}")
def change_status(ticket_id:int,status:StatusEnum,db:Session=Depends(get_db),current_user:User= Depends(require_role(["agent"]))):
    """Post API for managers to change the ticket status"""
    agent_id = current_user.id
    ticket = ticket_controller.change_status(ticket_id,status,agent_id,db)
    print(ticket)

    return{
        "status":"success",
        "message":"status changed sucessfully!",
        "updated_status":ticket.status
    }

@router.post("/escalate/{ticket_id}",response_model=BaseResponse)
def escalate(ticket_id:int,priority:PriorityEnum,db:Session=Depends(get_db),current_user:User= Depends(require_role(["manager"]))):
    """Post API for managers to escalate the ticket so that ticket priority changes"""
    ticket = ticket_controller.escalate(ticket_id,priority,db)
    return {
        "status":"success",
        "message":"Priority changed successfully"
    }

@router.get("/get_all_tickets")
def get_all_tickets(db:Session=Depends(get_db),current_user:User= Depends(require_role(["customer"]))):
    """Get API for customers to get all tickets"""
    customer_id = current_user.id
    tickets = ticket_controller.get_all_tickets(customer_id,db)
    return tickets

@router.post("/change_priority/{ticket_id}")
def change_priority(ticket_id:int,data:PriorityChange,db:Session=Depends(get_db),current_user:User= Depends(require_role(["agent"]))):
    """Post API for agents to change priority"""
    agent_id = current_user.id
    ticket = ticket_controller.change_priority(ticket_id,agent_id,data,db)
    return {
        "status":"success",
        "message":"priority changed successfully",
        "priority":ticket.priority

    }


