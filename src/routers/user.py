from fastapi import APIRouter,Depends
from src.schemas.user import SignupResponse,SignupRequest
from sqlalchemy.orm import Session
from src.controllers import user as user_controller 
from src.db.session import get_db

router = APIRouter(tags=["user"])

@router.post("/signup",response_model=SignupResponse)
def customer_signup(customer_data: SignupRequest,db:Session=Depends(get_db)):
    customer = user_controller.customer_signup(customer_data,db)
    return{
        "status":"success",
        "message":"Customer Registered successfully",
        "user_id":customer.id
    }

@router.post("/create_agent",response_model=SignupResponse)
def create_agent(agent_data: SignupRequest,db:Session=Depends(get_db)):
    agent = user_controller.create_agent(agent_data,db)
    return{
            "status":"success",
            "message":"Agent Registered successfully",
            "user_id":agent.id
        }


