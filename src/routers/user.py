from fastapi import APIRouter,Depends
from src.schemas.user import SignupResponse,SignupRequest
from sqlalchemy.orm import Session
from src.controllers import user as user_controller 
from src.db.session import get_db
from src.models.user import User
from src.authentication.auth import require_role

router = APIRouter(tags=["user"])

@router.post("/signup",response_model=SignupResponse)
def customer_signup(customer_data: SignupRequest,db:Session=Depends(get_db)):
    """Post API for users to register on the system"""
    customer = user_controller.customer_signup(customer_data,db)
    return{
        "status":"success",
        "message":"Customer Registered successfully",
        "user_id":customer.id
    }

@router.post("/create_agent",response_model=SignupResponse)
def create_agent(agent_data: SignupRequest,db:Session=Depends(get_db),current_user:User= Depends(require_role(["manager"]))):
    """Post API for managers to create agents"""
    agent = user_controller.create_agent(agent_data,db)
    return{
            "status":"success",
            "message":"Agent Registered successfully",
            "user_id":agent.id
        }

@router.get("/get_all_agents")
def get_all_agents(db:Session=Depends(get_db),current_user:User= Depends(require_role(["manager"]))):
    """Get API for managers to look at all agents in the system"""
    agents = user_controller.get_all_agents(db)
    return agents

@router.get("/get_user_by_id/{user_id}")
def get_user_by_id(user_id:int,db:Session=Depends(get_db),current_user:User= Depends(require_role(["manager"]))):
    """Get API to get user by ID"""
    user = user_controller.get_user_by_id(user_id,db)
    return user
