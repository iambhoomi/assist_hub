from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, func, true
from src.db.base import Base


class Category(Base):
    """Approved rows feed the dropdown. Unapproved rows are suggestions waiting for a manager."""
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False, unique=True)
    description = Column(String)                                   # why it was suggested
    is_approved = Column(Boolean, nullable=False, server_default=true())
    suggested_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, server_default=func.now())