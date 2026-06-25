from src.db.base import Base
from sqlalchemy import Column,Integer,ForeignKey,String
from sqlalchemy.orm import relationship

class ChatHistory(Base):

    __tablename__="chat_history"

    id = Column(Integer,primary_key=True)
    ticket_id = Column(Integer,ForeignKey("tickets.id"))
    sender = Column(String)
    message = Column(String)

    ticket = relationship("Ticket",back_populates="chat_history")
    