from src.service import agent_queue as agent_queue_service
from src.exceptions.exceptions import ServiceError
from fastapi import HTTPException,status
from src.exceptions.user import UserNotFound,InvalidUser
from src.exceptions.queue import QueueNotFound,NotAssigned

def get_agent_queue(agent_id,db):
    try:
        return agent_queue_service.get_agent_queue(agent_id,db)
    except UserNotFound:
        raise HTTPException(status_code=400,detail="Couldn't found user")
    except InvalidUser:
        raise HTTPException(status_code=400,detail="Only agents are allowed")
    except ServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e))

def pick_a_ticket_from_queue(agent_id,ticket_id,db):
    try:
        return agent_queue_service.pick_a_ticket_from_queue(agent_id,ticket_id,db)
    except NotAssigned:
        raise HTTPException(status_code=400,detail="Queue not assigned")
    except ServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e))
