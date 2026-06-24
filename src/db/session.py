from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from src.utils.config import settings

DB_URL = settings.get_db_url()
engine = create_engine(DB_URL)
SessionLocal = sessionmaker(bind=engine)

def get_db():
    try:
        db = SessionLocal()
        yield db   
    finally:
        db.close()