from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.authentication.auth import require_role
from src.controllers import analytics as analytics_controller
from src.db.session import get_db
from src.models.user import User
from src.schemas.analytics import AnalyticsOut

router = APIRouter(tags=["analytics"])


@router.get("/analytics/summary", response_model=AnalyticsOut)
def summary(db: Session = Depends(get_db), current_user: User = Depends(require_role(["manager", "agent"]))):
    """Dashboard numbers. A manager sees the whole desk, an agent sees only their own tickets."""
    return analytics_controller.get_summary(current_user, db)