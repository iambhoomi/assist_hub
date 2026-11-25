from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.controllers import user as user_controller
from src.db.session import get_db
from src.models.user import User
from src.schemas.base_response import BaseResponse
from src.schemas.user import (SignupResponse, SignupRequest, AgentCreateRequest, ChangePasswordRequest,
                              ProfileUpdate, UserOut, MeOut, AgentOut)
from src.authentication.auth import require_role, get_current_user

router = APIRouter(tags=["user"])


@router.get("/me", response_model=MeOut)
def me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Who am I? Includes profile fields and whether a password change is required."""
    return user_controller.get_me(current_user, db)


@router.put("/me/profile", response_model=MeOut)
def update_profile(data: ProfileUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Update your phone and company"""
    return user_controller.update_profile(current_user, data, db)


@router.post("/change_password", response_model=BaseResponse)
def change_password(data: ChangePasswordRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Used for the forced first-login change and for normal password changes"""
    user_controller.change_password(current_user, data, db)
    return {"status": "success", "message": "Password updated."}


@router.post("/signup", response_model=SignupResponse, status_code=status.HTTP_201_CREATED)
def customer_signup(customer_data: SignupRequest, db: Session = Depends(get_db)):
    """Customers register themselves"""
    customer = user_controller.customer_signup(customer_data, db)
    return {"status": "success", "message": "Account created. You can sign in now.", "user_id": customer.id}


@router.post("/create_agent", response_model=SignupResponse, status_code=status.HTTP_201_CREATED)
def create_agent(agent_data: AgentCreateRequest, db: Session = Depends(get_db),
                 current_user: User = Depends(require_role(["manager"]))):
    """Manager invites an agent. A temporary password is emailed, and the agent must change it at first sign-in."""
    agent = user_controller.create_agent(agent_data, db)
    return {"status": "success", "message": f"Invite sent to {agent.email}.", "user_id": agent.id}


@router.get("/get_all_agents", response_model=List[AgentOut])
def get_all_agents(db: Session = Depends(get_db), current_user: User = Depends(require_role(["manager", "agent"]))):
    return user_controller.get_all_agents(db)


@router.get("/get_user_by_id/{user_id}", response_model=UserOut)
def get_user_by_id(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(["manager"]))):
    return user_controller.get_user_by_id(user_id, db)