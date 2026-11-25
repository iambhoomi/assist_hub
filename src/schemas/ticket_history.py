from datetime import datetime, timezone
from pydantic import BaseModel

from src.models.ticket import StatusEnum


def _utc(t):
    """History times are stored as UTC without a zone. Mark them UTC so the browser can show Indian time."""
    return t.replace(tzinfo=timezone.utc) if t else None


class HistoryOut(BaseModel):
    id: int
    ticket_id: int
    customer_id: int | None = None
    agent_id: int | None = None
    agent_name: str | None = None
    action_performed: str | None = None
    previous_status: StatusEnum | None = None
    current_status: StatusEnum | None = None
    created_at: datetime | None = None
    resolved_at: datetime | None = None

    @classmethod
    def from_history(cls, h):
        return cls(
            id=h.id, ticket_id=h.ticket_id, customer_id=h.customer_id, agent_id=h.agent_id,
            agent_name=h.agent.name if h.agent else None,
            action_performed=h.action_performed,
            previous_status=h.previous_status, current_status=h.current_status,
            created_at=_utc(h.created_at), resolved_at=_utc(h.resolved_at),
        )