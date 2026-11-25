from src.db.base import Base
from sqlalchemy import Column, Integer, ForeignKey, String, DateTime, func
from sqlalchemy.orm import relationship


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"))
    sender = Column(String)  # user id as a string
    message = Column(String)
    created_at = Column(DateTime, server_default=func.now())  # new rows get UTC from the app

    ticket = relationship("Ticket", back_populates="chat_history")