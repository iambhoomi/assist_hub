from src.db.base import Base
from sqlalchemy import Column, Integer, String, ForeignKey


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"))  # NEW: which ticket it belongs to
    s3_key = Column(String)
    s3_url = Column(String)
    filename = Column(String)
    content_type = Column(String)                          # NEW
    size = Column(Integer)                                 # NEW: bytes