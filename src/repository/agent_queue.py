from src.models.agent_queue import AgentQueue
from src.repository import ticket as ticket_repo

def add_to_queue(agent_id,ticket_id,status,db):
    ticket= ticket_repo.get_ticket_by_id(ticket_id,db)
    if ticket:
        ticket.status = status
        return ticket
    else:
        queue = AgentQueue(ticket_id=ticket_id,
                            agent_id = agent_id,
                            ticket_status=status)
        db.add(queue)
        db.commit()
        db.refresh(queue)
        return queue

def get_agent_queue_by_id(agent_id,db):
    queue = db.query(AgentQueue).filter(AgentQueue.agent_id==agent_id).all()
    return queue
