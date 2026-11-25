from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.authentication.auth import require_role
from src.controllers import ticket_history as ticket_history_controller
from src.db.session import get_db
from src.models.user import User
from src.schemas.ticket_history import HistoryOut

router = APIRouter(tags=["ticket_history"])

ALLOWED_ROLES = ["manager", "customer", "agent"]


@router.get("/get_ticket_history/{ticket_id}", response_model=List[HistoryOut])
def get_ticket_history(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(ALLOWED_ROLES)),
):
    """Full timeline of a ticket. Customer: own, agent: assigned, manager: all."""
    rows = ticket_history_controller.get_ticket_history(ticket_id, current_user, db)
    return [HistoryOut.from_history(h) for h in rows]


@router.get("/get_customer_history/{customer_id}", response_model=List[HistoryOut])
def get_customer_history(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(ALLOWED_ROLES)),
):
    """A customer's history. Customer: own, agent: their assigned tickets, manager: any."""
    rows = ticket_history_controller.get_customer_history(customer_id, current_user, db)
    return [HistoryOut.from_history(h) for h in rows]