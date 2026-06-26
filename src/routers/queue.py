from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from src.controllers import agent_queue as agent_queue_controller
from src.controllers import manager_queue as manager_queue_controller
from src.authentication.auth import require_role
from src.models.user import User
from src.db.session import get_db

router = APIRouter(tags=["queue"])

@router.post("/get_agent_queue")
def get_agent_queue(agent_id:int,db:Session=Depends(get_db),current_user:User= Depends(require_role(["agent"]))):
    """Post API for agents to get agent queue"""
    agent_id=current_user.id
    queue = agent_queue_controller.get_agent_queue(agent_id,db)
    return queue

@router.post("/get_manager_queue")
def get_manager_queue(db:Session=Depends(get_db),current_user:User= Depends(require_role(["manager"]))):
    """Post API for managers to get manager queue"""
    queue = manager_queue_controller.get_manager_queue(db)
    return queue

@router.post("/pick_a_ticket_from_queue/{ticket_id}")
def pick_ticket_from_queue(agent_id,ticket_id,db:Session=Depends(get_db),current_user:User= Depends(require_role(["agent"]))):
    """Post API for agents to pick a ticket from 
        the queue after that the status of agent changes from assigned to working"""
    agent_id = current_user.id
    queue = agent_queue_controller.pick_a_ticket_from_queue(agent_id,ticket_id,db)
    return {
        "status":"success",
        "message":"Agent status changed successfully"
    }

