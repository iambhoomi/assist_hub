from src.db.base import Base
from sqlalchemy import Column,Integer,ForeignKey,String
from sqlalchemy.orm import relationship

class Rating(Base):

    __tablename__ ="ratings"

    id = Column(Integer,primary_key=True)
    ticket_id = Column(Integer,ForeignKey("tickets.id"))
    stars = Column(Integer)
    comments = Column(String)

    tickets = relationship("Ticket",back_populates="ratings")
    
