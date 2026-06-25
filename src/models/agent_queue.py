from src.db.base import Base
from sqlalchemy import Column,Integer,ForeignKey
from sqlalchemy.orm import relationship

class AgentQueue(Base):

    __tablename__="agent_queue"

    id = Column(Integer,primary_key=True)
    ticket_id = Column(Integer,ForeignKey("tickets.id"))
    agent_id = Column(Integer,ForeignKey("users.id"))

    users = relationship("User",back_populates="agent_queue")
    tickets = relationship("Ticket",back_populates="agent_queue")
    
