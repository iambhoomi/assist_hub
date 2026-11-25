from datetime import datetime, timezone
from pydantic import BaseModel, Field, field_validator


class MessageRequest(BaseModel):
    text: str = Field(..., max_length=2000)

    @field_validator("text")
    @classmethod
    def clean(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Please type a message")
        return v


class MessageOut(BaseModel):
    id: int
    ticket_id: int
    sender_id: int | None = None
    sender_name: str
    sender_role: str  # "customer" or "agent"
    message: str
    created_at: datetime | None = None  # UTC, serialized with a trailing Z

    @classmethod
    def from_row(cls, m, ticket, names: dict):
        sid = int(m.sender) if m.sender and m.sender.isdigit() else None
        return cls(
            id=m.id, ticket_id=m.ticket_id, sender_id=sid,
            sender_name=names.get(sid, "Unknown"),
            sender_role="customer" if sid == ticket.customer_id else "agent",
            message=m.message or "",
            created_at=m.created_at.replace(tzinfo=timezone.utc) if m.created_at else None,
        )