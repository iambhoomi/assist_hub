from src.db.base import Base
from sqlalchemy.orm import relationship
from sqlalchemy import Column, Integer, String, ForeignKey
from enum import Enum
from sqlalchemy import Enum as SQLEnum


class StatusEnum(str, Enum):
    RAISED = "raised"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    RE_ASSIGNED = "re_assigned"
    STUCK = "stuck"


class PriorityEnum(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True)
    description = Column(String)
    status = Column(SQLEnum(StatusEnum))
    customer_id = Column(Integer, ForeignKey("users.id"))
    assigned_to = Column(Integer, ForeignKey("users.id"))
    priority = Column(SQLEnum(PriorityEnum))
    category_name = Column(String)          # the category shown on the ticket
    customer_ticket_no = Column(Integer)    # 1 for a customer's first ticket
    agent_ticket_no = Column(Integer)       # NEW: 1 for the first ticket an agent was given

    users = relationship("User", back_populates="tickets", foreign_keys=[customer_id])
    assignee = relationship("User", back_populates="assigned_tickets", foreign_keys=[assigned_to])

    agent_queue = relationship("AgentQueue", back_populates="tickets")
    manager_queue = relationship("ManagerQueue", back_populates="tickets")
    rating = relationship("Rating", back_populates="ticket")
    history = relationship("TicketHistory", back_populates="ticket")
    chat_history = relationship("ChatHistory", back_populates="ticket")