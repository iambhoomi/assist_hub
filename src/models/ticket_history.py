from src.db.base import Base
from sqlalchemy import Column,String,Integer,ForeignKey,DateTime,Enum
from src.models.ticket import StatusEnum
from sqlalchemy.orm import relationship

class TicketHistory(Base):

    __tablename__="ticket_history"

    id = Column(Integer,primary_key=True)
    ticket_id = Column(Integer,ForeignKey("tickets.id"))
    customer_id = Column(Integer,ForeignKey("users.id"))
    action_performed = Column(String)
    previous_status = Column(Enum(StatusEnum))
    current_status = Column(Enum(StatusEnum))
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
    resolved_at = Column(DateTime)

    ticket = relationship("Ticket",back_populates="history")
    user = relationship("User",back_populates="history")

    
    


