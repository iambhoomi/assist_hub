from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.authentication.auth import require_role
from src.controllers import copilot as copilot_controller
from src.db.session import get_db
from src.models.user import User
from src.schemas.copilot import CopilotRequest, CopilotResponse

router = APIRouter(tags=["Copilot"])


@router.post("/call_copilot", response_model=CopilotResponse)
def call_copilot(
    data: CopilotRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["agent"])),
):
    """Agents talk to the Copilot. It acts only with the agent's own permissions."""
    return copilot_controller.call_copilot(data, current_user, db)