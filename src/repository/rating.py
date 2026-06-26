from src.exceptions.exceptions import RepositoryError
from sqlalchemy.exc import SQLAlchemyError
from src.models.ratings import Rating

def add_rating(ticket_id:int,rating_data,db):
    try:
        rating = Rating(ticket_id=ticket_id,
                        stars = rating_data.stars,
                        comments=rating_data.comment)
        db.add(rating)
        db.commit()
        db.refresh(rating)
        return rating
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e

def get_all_rating(db):
    try:
        ratings = db.query(Rating).all()
        return ratings
    except SQLAlchemyError as e:
        raise RepositoryError(f"{e}") from e
    
    