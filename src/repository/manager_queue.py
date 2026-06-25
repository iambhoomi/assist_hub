from src.models.manager_queue import ManagerQueue

def add_to_queue(ticket_id,customer_id,db):
    queue = ManagerQueue(ticket_id=ticket_id,
                         user_id = customer_id)
    db.add(queue)
    db.commit()
    db.refresh(queue)
    return queue

def remove_from_queue(ticket_id,db):
    queue = db.query(ManagerQueue).filter(ManagerQueue.ticket_id==ticket_id).first()
    db.delete(queue)
    db.commit()
    return queue