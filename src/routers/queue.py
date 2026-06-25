from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from src.controllers import agent_queue as agent_queue_controller
from src.db.session import get_db

router = APIRouter(tags=["queue"])

@router.post("/get_agent_queue/{agent_id}")
def get_agent_queue(agent_id:int,db:Session=Depends(get_db)):
    queue = agent_queue_controller.get_agent_queue(agent_id,db)
    return queue

@router.post("/pick_a_ticket_from_queue/{agent_id}")
def pick_a_ticket_from_queue(agent_id,db:Sessio)
agent_queue_controller.pick_a_ticket_from_queue