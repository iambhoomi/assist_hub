from src.db.base import Base
from sqlalchemy import Column,Integer,String

class Document(Base):
    __tablename__="documents"
    id = Column(Integer,primary_key=True)
    s3_key = Column(String)
    s3_url = Column(String)
    filename = Column(String)

