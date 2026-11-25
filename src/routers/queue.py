from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.controllers import agent_queue as agent_queue_controller
from src.controllers import manager_queue as manager_queue_controller
from src.authentication.auth import require_role
from src.models.user import User
from src.db.session import get_db
from src.schemas.ticket import TicketOut, ticket_out
from src.schemas.base_response import BaseResponse

router = APIRouter(tags=["queue"])


@router.get("/get_agent_queue", response_model=List[TicketOut])
def get_agent_queue(db: Session = Depends(get_db), current_user: User = Depends(require_role(["agent"]))):
    """The signed-in agent's own tickets (never anyone else's), newest first"""
    rows = agent_queue_controller.get_agent_queue(current_user.id, db)
    rows = sorted(rows, key=lambda r: r.id, reverse=True)
    return [ticket_out(r.tickets) for r in rows if r.tickets is not None]


@router.get("/get_manager_queue", response_model=List[TicketOut])
def get_manager_queue(db: Session = Depends(get_db), current_user: User = Depends(require_role(["manager"]))):
    """Every ticket in the system with customer, agent, priority and status"""
    rows = manager_queue_controller.get_manager_queue(db)
    return [ticket_out(r.tickets) for r in rows if r.tickets is not None]


@router.post("/pick_a_ticket_from_queue/{ticket_id}", response_model=BaseResponse)
def pick_ticket_from_queue(ticket_id: int, db: Session = Depends(get_db),
                           current_user: User = Depends(require_role(["agent"]))):
    """Agent starts working on an assigned ticket (status becomes in progress)"""
    agent_queue_controller.pick_a_ticket_from_queue(current_user.id, ticket_id, db)
    return {"status": "success", "message": "You're now working on this ticket"}