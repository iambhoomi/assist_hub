from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from src.service import copilot as copilot_service
from src.db.session import get_db
from src.authentication.auth import require_role
from src.schemas.copilot import CopilotRequest

router = APIRouter(tags=["Copilot"])


@router.post("/call_copilot")
def call_copilot(data : CopilotRequest,db:Session=Depends(get_db)):
    """Post API for managers to create agents"""
    res= copilot_service.call_copilot(data,db)
    return res
