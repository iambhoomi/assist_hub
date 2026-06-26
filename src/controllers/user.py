from src.service import user as user_service
from src.exceptions.user import UserAlreadyExists
from fastapi import HTTPException,status
from src.exceptions.exceptions import ServiceError

def customer_signup(customer_data,db):
    try:
        return user_service.customer_signup(customer_data,db)
    except UserAlreadyExists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail="User already exists")
    except ServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e))
    
def create_agent(agent_data,db):
    try:
        return user_service.create_agent(agent_data,db)
    except UserAlreadyExists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail="user already exists")
    except ServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e))

def get_all_agents(db):
    try:
        return user_service.get_all_agents(db)
    except ServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e))
    
def get_user_by_id(user_id,db):
    try:
        return user_service.get_user_by_id(user_id,db)

    except ServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e))
    
    