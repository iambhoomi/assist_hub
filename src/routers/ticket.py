from typing import List

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.models.user import User
from src.models.ticket import StatusEnum, PriorityEnum
from src.controllers import ticket as ticket_controller
from src.authentication.auth import require_role, get_current_user
from src.service.s3 import URL_EXPIRY
from src.schemas.category import CategorySet
from src.schemas.rating import RatingOut
from src.schemas.ticket import (
    TicketRaise, PriorityChange, RaiseResponse, TicketIdResponse, StatusResponse, PriorityResponse,
    TicketOut, TicketDetail, AttachmentOut, AttachmentUrl, ticket_out,
)

router = APIRouter(tags=["tickets"])


def ticket_form(description: str = Form(...), category: str = Form(...), category_note: str | None = Form(None)) -> TicketRaise:
    """Reads the multipart form fields and applies the TicketRaise rules."""
    try:
        return TicketRaise(description=description, category=category, category_note=category_note)
    except ValidationError as e:
        raise RequestValidationError(e.errors(include_context=False))


@router.post("/raise_ticket", response_model=RaiseResponse, status_code=status.HTTP_201_CREATED)
def raise_ticket(
    ticket_data: TicketRaise = Depends(ticket_form),
    files: List[UploadFile] = File(default=[]),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["customer"])),
):
    """Customers raise a ticket (form fields: description, category, category_note, optional files)"""
    ticket = ticket_controller.raise_ticket(ticket_data, files, current_user.id, db)
    return {"status": "success", "message": "Ticket raised successfully", "ticket_id": ticket.id}


@router.post("/assign_agent", response_model=TicketIdResponse)
def assign_agent(agent_id: int, ticket_id: int, db: Session = Depends(get_db),
                 current_user: User = Depends(require_role(["manager"]))):
    ticket = ticket_controller.assign_agent(agent_id, ticket_id, db)
    return {"status": "success", "message": "Agent assigned successfully", "ticket_id": ticket.id}


@router.post("/re_assign_agent", response_model=TicketIdResponse)
def re_assign_agent(agent_id: int, ticket_id: int, db: Session = Depends(get_db),
                    current_user: User = Depends(require_role(["manager"]))):
    ticket = ticket_controller.re_assign_agent(agent_id, ticket_id, db, current_user)
    return {"status": "success", "message": "Ticket re-assigned successfully", "ticket_id": ticket.id}


@router.post("/unassign_agent", response_model=TicketIdResponse)
def unassign_agent(ticket_id: int, db: Session = Depends(get_db),
                   current_user: User = Depends(require_role(["manager"]))):
    """Manager's undo: puts an assigned ticket back in the queue as Raised"""
    ticket = ticket_controller.unassign_agent(ticket_id, db)
    return {"status": "success", "message": "Ticket is back in the queue", "ticket_id": ticket.id}


@router.post("/change_status/{ticket_id}", response_model=StatusResponse)
def change_status(ticket_id: int, status: StatusEnum, db: Session = Depends(get_db),
                  current_user: User = Depends(require_role(["agent"]))):
    ticket = ticket_controller.change_status(ticket_id, status, current_user.id, db)
    return {"status": "success", "message": "Status changed successfully", "updated_status": ticket.status}


@router.post("/tickets/{ticket_id}/category", response_model=TicketIdResponse)
def set_category(ticket_id: int, data: CategorySet, db: Session = Depends(get_db),
                 current_user: User = Depends(require_role(["agent", "manager"]))):
    """Agent (own ticket) or manager sets a ticket's category. A new category from an agent waits for approval."""
    ticket = ticket_controller.set_category(ticket_id, data, current_user, db)
    return {"status": "success", "message": "Category updated", "ticket_id": ticket.id}


@router.post("/escalate/{ticket_id}", response_model=PriorityResponse)
def escalate(ticket_id: int, priority: PriorityEnum, db: Session = Depends(get_db),
             current_user: User = Depends(require_role(["manager"]))):
    ticket = ticket_controller.escalate(ticket_id, priority, db)
    return {"status": "success", "message": "Priority changed successfully", "priority": ticket.priority}


@router.get("/get_all_tickets", response_model=List[TicketOut])
def get_all_tickets(db: Session = Depends(get_db), current_user: User = Depends(require_role(["customer"]))):
    """Customers list their own tickets"""
    return [ticket_out(t) for t in ticket_controller.get_all_tickets(current_user.id, db)]


@router.get("/tickets/{ticket_id}", response_model=TicketDetail)
def get_ticket(ticket_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """One ticket with attachments and rating. Customer: own, agent: assigned, manager: any."""
    ticket, docs, extra = ticket_controller.get_ticket_detail(ticket_id, current_user, db)
    rating = ticket.rating[0] if ticket.rating else None
    return TicketDetail(
        **ticket_out(ticket).model_dump(),
        attachments=[AttachmentOut.model_validate(d) for d in docs],
        rating=RatingOut.model_validate(rating) if rating else None,
        **extra,
    )


@router.get("/attachments/{doc_id}", response_model=AttachmentUrl)
def get_attachment_url(doc_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """A short-lived presigned S3 link to view the file (same access rule as the ticket)"""
    filename, url = ticket_controller.get_attachment_url(doc_id, current_user, db)
    return {"filename": filename, "url": url, "expires_in": URL_EXPIRY}