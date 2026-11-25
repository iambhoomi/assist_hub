from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, func, false
from sqlalchemy.orm import relationship
from src.db.base import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    phone = Column(String)
    city = Column(String)      # customers
    team = Column(String)      # agents, for example "Billing"
    must_change_password = Column(Boolean, nullable=False, server_default=false())
    created_at = Column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="profile")