from src.models.manager_queue import ManagerQueue

def add_to_queue(ticket_id,customer_id,db):
    queue = ManagerQueue(ticket_id=ticket_id,
                         user_id = customer_id,
                         escalate=False)
    db.add(queue)
    db.commit()
    db.refresh(queue)
    return queue

# def remove_from_queue(ticket_id,db):
#     queue = db.query(ManagerQueue).filter(ManagerQueue.ticket_id==ticket_id).first()
#     if queue:
#         db.delete(queue)
#         db.commit()
#         return queue
    
def escalate(ticket_id,db):
    queue = db.query(ManagerQueue).filter(ManagerQueue.ticket_id==ticket_id).first()
    queue.escalate = True
    db.commit()
    db.refresh(queue)
    return queue

def add_agent(ticket_id,agent_id,db):
    queue=db.query(ManagerQueue).filter(ManagerQueue.ticket_id==ticket_id).first()
    queue.agent_id=agent_id
    db.commit()
    db.refresh(queue)
    