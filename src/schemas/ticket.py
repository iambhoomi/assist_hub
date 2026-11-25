from pydantic import BaseModel, ConfigDict, field_validator

from src.schemas.base_response import BaseResponse
from src.schemas.rating import RatingOut
from src.models.ticket import PriorityEnum, StatusEnum
from src.utils.validators import clean_category


class TicketRaise(BaseModel):
    description: str
    category: str                      # picked from the dropdown, or typed after choosing "Other"
    category_note: str | None = None   # only needed when the category is new

    @field_validator("description")
    @classmethod
    def validate_desc(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 10:
            raise ValueError("Please describe the problem in at least 10 characters")
        if len(v) > 2000:
            raise ValueError("Description is too long (maximum 2000 characters)")
        return v

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        v = clean_category(v)
        if not v:
            raise ValueError("Choose a category, or choose Other and type your own")
        return v

    @field_validator("category_note")
    @classmethod
    def validate_note(cls, v):
        v = " ".join((v or "").split())
        return v[:300] or None


class PriorityChange(BaseModel):
    priority: PriorityEnum


class TicketIdResponse(BaseResponse):
    ticket_id: int


RaiseResponse = TicketIdResponse


class StatusResponse(BaseResponse):
    updated_status: StatusEnum


class PriorityResponse(BaseResponse):
    priority: PriorityEnum


class AttachmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    filename: str
    content_type: str | None = None
    size: int | None = None


class AttachmentUrl(BaseModel):
    filename: str
    url: str
    expires_in: int


class TicketOut(BaseModel):
    id: int
    number: int | None = None        # the customer's own number
    agent_number: int | None = None  # the agent's own number
    description: str
    status: StatusEnum
    priority: PriorityEnum | None
    category_label: str | None = None
    customer_id: int
    customer_name: str | None = None
    assigned_to: int | None = None
    assignee_name: str | None = None


class TicketDetail(TicketOut):
    attachments: list[AttachmentOut] = []
    rating: RatingOut | None = None
    customer_email: str | None = None
    assignee_team: str | None = None
    category_note: str | None = None
    category_pending: bool = False


def ticket_out(t) -> TicketOut:
    return TicketOut(
        id=t.id,
        number=t.customer_ticket_no,
        agent_number=t.agent_ticket_no,
        description=t.description,
        status=t.status,
        priority=t.priority,
        category_label=t.category_name,
        customer_id=t.customer_id,
        customer_name=t.users.name if t.users else None,
        assigned_to=t.assigned_to,
        assignee_name=t.assignee.name if t.assignee else None,
    )