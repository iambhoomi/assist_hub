from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.controllers import rating as rating_controller
from src.schemas.rating import RatingRequest, RatingResponse, RatingListResponse, RatingDetail
from src.db.session import get_db
from src.authentication.auth import require_role
from src.models.user import User

router = APIRouter(tags=["rating"])


def _listing(ratings, message: str) -> dict:
    items = [RatingDetail.from_rating(r) for r in ratings]
    average = round(sum(i.stars for i in items) / len(items), 2) if items else None
    return {"status": "success", "message": message, "average": average, "ratings": items}


@router.post("/add_rating/{ticket_id}", response_model=RatingResponse, status_code=status.HTTP_201_CREATED)
def add_rating(ticket_id: int, rating_data: RatingRequest, db: Session = Depends(get_db),
               current_user: User = Depends(require_role(["customer"]))):
    """Customers rate their own resolved ticket (once)"""
    rating = rating_controller.add_rating(ticket_id, rating_data, current_user, db)
    return {"status": "success", "message": "Thanks for your feedback!", "rating_id": rating.id}


@router.get("/get_all_rating", response_model=RatingListResponse)
def get_all_rating(db: Session = Depends(get_db), current_user: User = Depends(require_role(["manager"]))):
    """Managers see every rating, who gave it, which agent it is for, and the average"""
    return _listing(rating_controller.get_all_ratings(db), "Fetched all ratings")


@router.get("/my_ratings", response_model=RatingListResponse)
def my_ratings(db: Session = Depends(get_db), current_user: User = Depends(require_role(["agent"]))):
    """An agent's own ratings: rated tickets that are assigned to them"""
    mine = [r for r in rating_controller.get_all_ratings(db) if r.ticket and r.ticket.assigned_to == current_user.id]
    return _listing(mine, "Fetched your ratings")