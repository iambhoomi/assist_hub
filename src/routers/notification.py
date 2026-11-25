from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.authentication.auth import get_current_user
from src.controllers import notification as notification_controller
from src.db.session import get_db
from src.models.user import User
from src.schemas.base_response import BaseResponse
from src.schemas.notification import NotificationList

router = APIRouter(tags=["notifications"])


@router.get("/notifications", response_model=NotificationList)
def get_notifications(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Your latest notifications and how many are unread"""
    return notification_controller.get_notifications(current_user.id, db)


@router.post("/notifications/read", response_model=BaseResponse)
def mark_read(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Mark all of your notifications as read"""
    notification_controller.mark_all_read(current_user.id, db)
    return {"status": "success", "message": "All caught up."}