from src.models.agent_queue import AgentQueue

def add_to_queue(agent_id,ticket_id,db):
    queue = AgentQueue(ticket_id=ticket_id,
                         agent_id = agent_id)
    db.add(queue)
    db.commit()
    db.refresh(queue)
    return queue
