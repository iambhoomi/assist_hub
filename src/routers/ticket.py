from fastapi import APIRouter,Depends
from src.schemas.ticket import TicketRaise 
from sqlalchemy.orm import Session
from src.service import ticket as ticket_service
from src.db.session import get_db
from src.schemas.ticket import RaiseResponse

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

