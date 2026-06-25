from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from src.controllers import agent_queue as agent_queue_controller
from src.controllers import manager_queue as manager_queue_controller

from src.db.session import get_db

router = APIRouter(tags=["queue"])

@router.post("/get_agent_queue/{agent_id}")
def get_agent_queue(agent_id:int,db:Session=Depends(get_db)):
    queue = agent_queue_controller.get_agent_queue(agent_id,db)
    return queue

@router.post("/get_manager_queue/{manager_id}")
def get_manager_queue(manager_id:int,db:Session=Depends(get_db)):
    queue = manager_queue_controller.get_manager_queue(manager_id,db)
    return queue

@router.post("/pick_a_ticket_from_queue/{agent_id}/{ticket_id}")
def pick_a_ticket_from_queue(agent_id,ticket_id,db:Session=Depends(get_db)):
    queue = agent_queue_controller.pick_a_ticket_from_queue(agent_id,ticket_id,db)
    return queue