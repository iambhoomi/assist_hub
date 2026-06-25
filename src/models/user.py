from src.db.base import Base
from sqlalchemy import Column,Integer,String,DateTime,Boolean
from sqlalchemy import Enum as SQLEnum
from enum import Enum
from sqlalchemy.orm import relationship

class RoleEnum(str,Enum):
    CUSTOMER = "customer"
    MANAGER = "manager"
    AGENT = "agent"

class User(Base):
    __tablename__="users"
    
    id = Column(Integer,primary_key=True)
    name = Column(String)
    email = Column(String)
    password = Column(String)
    # created_at = Column(DateTime)
    # updated_at = Column(DateTime)
    # is_active = Column(Boolean)
    role = Column(SQLEnum(RoleEnum))

    tickets = relationship("Ticket",back_populates="users",foreign_keys="Ticket.customer_id")
    assigned_tickets= relationship("Ticket",back_populates="assignee",foreign_keys="Ticket.assigned_to")
    
    agent_queue= relationship("AgentQueue",back_populates="users")
    manager_queue = relationship("ManagerQueue",back_populates="users",foreign_keys="ManagerQueue.user_id")
    manager_queue_agent = relationship("ManagerQueue",back_populates="agents",foreign_keys="ManagerQueue.agent_id")
    history = relationship("TicketHistory",back_populates="user",foreign_keys="TicketHistory.customer_id")
    ticket_history = relationship("TicketHistory",back_populates="agent",foreign_keys="TicketHistory.agent_id")


 