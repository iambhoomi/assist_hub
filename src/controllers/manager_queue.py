from src.service import manager_queue as manager_queue_service
from src.exceptions.exceptions import ServiceError
from fastapi import HTTPException,status
from src.exceptions.user import UserNotFound,InvalidUser
from src.exceptions.queue import QueueNotFound,NotAssigned

def get_manager_queue(manager_id,db):
    try:
        return manager_queue_service.get_manager_queue(manager_id,db)
    except UserNotFound:
        raise HTTPException(status_code=400,detail="Couldn't found user")
    except InvalidUser:
        raise HTTPException(status_code=400,detail="Only managers are allowed")
    except ServiceError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e))
