from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, false
from src.db.base import Base


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"))
    message = Column(String, nullable=False)
    is_read = Column(Boolean, nullable=False, server_default=false())
    created_at = Column(DateTime)