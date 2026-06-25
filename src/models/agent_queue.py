from src.db.base import Base
from sqlalchemy import Column,Integer,ForeignKey
from src.models.ticket import StatusEnum
from sqlalchemy.orm import relationship
from sqlalchemy import Enum as SQLEnum
from enum import Enum

class AgentStatus(str,Enum):
    ASSIGNED = "assigned"
    WORKING = "working"

class AgentQueue(Base):

    __tablename__="agent_queue"

    id = Column(Integer,primary_key=True)
    ticket_id = Column(Integer,ForeignKey("tickets.id"))
    agent_id = Column(Integer,ForeignKey("users.id"))
    ticket_status = Column(SQLEnum(StatusEnum))
    agent_status = Column(SQLEnum(AgentStatus)) 

    users = relationship("User",back_populates="agent_queue")
    tickets = relationship("Ticket",back_populates="agent_queue")
    
