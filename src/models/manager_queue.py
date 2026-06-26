from src.db.base import Base
from sqlalchemy import Column,Integer,ForeignKey,Boolean
from sqlalchemy.orm import relationship

class ManagerQueue(Base):
    """This is for showing raised ticket to the manager"""
    __tablename__="Manager_queue"

    id = Column(Integer,primary_key=True)
    ticket_id = Column(Integer,ForeignKey("tickets.id"))
    user_id = Column(Integer,ForeignKey("users.id"))
    escalate = Column(Boolean)
    agent_id = Column(Integer,ForeignKey("users.id"))
    
    users = relationship("User",back_populates="manager_queue",foreign_keys=[user_id])
    agents = relationship("User",back_populates="manager_queue_agent",foreign_keys=[agent_id])

    tickets = relationship("Ticket",back_populates="manager_queue")
    
    