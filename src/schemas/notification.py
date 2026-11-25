from datetime import datetime, timezone
from typing import List
from pydantic import BaseModel


class NotificationOut(BaseModel):
    id: int
    message: str
    ticket_id: int | None = None
    is_read: bool
    created_at: datetime | None = None


class NotificationList(BaseModel):
    unread: int
    items: List[NotificationOut]


def notification_out(n) -> NotificationOut:
    return NotificationOut(
        id=n.id, message=n.message, ticket_id=n.ticket_id, is_read=bool(n.is_read),
        created_at=n.created_at.replace(tzinfo=timezone.utc) if n.created_at else None,
    )