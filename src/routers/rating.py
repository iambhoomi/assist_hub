from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from src.controllers import rating as rating_controller 
from src.schemas.rating import RatingRequest,RatingResponse
from src.db.session import get_db
from src.authentication.auth import require_role
from src.models.user import User

router = APIRouter(tags=["rating"])

@router.post("/add_rating/{ticket_id}",response_model=RatingResponse)
def add_rating(ticket_id:int,rating_data:RatingRequest,db:Session=Depends(get_db),current_user:User= Depends(require_role(["manager","customer","agent"]))):
    """Post API for customers to give their feedback to the system 
       after the ticket is resolved"""
    rating = rating_controller.add_rating(ticket_id,rating_data,db)
    return{"status":"success",
           "message":"Rating added successfully",
           "rating_id":rating.id
    }

@router.get("/get_all_rating")
def get_all_rating(db:Session=Depends(get_db),current_user:User= Depends(require_role(["manager"]))):
    """Get API for managers to get all the ratings"""
    ratings = rating_controller.get_all_ratings(db)
    return{"status":"success",
           "message":"Fetched all ratings successfully",
           "ratings":ratings
    }


    