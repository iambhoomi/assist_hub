from src.models.manager_queue import ManagerQueue
from src.exceptions.exceptions import RepositoryError
from sqlalchemy.exc import SQLAlchemyError
from src.exceptions.queue import QueueNotFound

def add_to_queue(ticket_id,customer_id,db):
    try:
        queue = ManagerQueue(ticket_id=ticket_id,
                            user_id = customer_id,
                            escalate=False)
        db.add(queue)
        db.commit()
        db.refresh(queue)
        return queue
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e

# def remove_from_queue(ticket_id,db):
#     queue = db.query(ManagerQueue).filter(ManagerQueue.ticket_id==ticket_id).first()
#     if queue:
#         db.delete(queue)
#         db.commit()
#         return queue
    
def escalate(ticket_id,db):
    try:
        queue = db.query(ManagerQueue).filter(ManagerQueue.ticket_id==ticket_id).first()
        if not queue:
            raise QueueNotFound()
        queue.escalate = True
        db.commit()
        db.refresh(queue)
        return queue
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e

def add_agent(ticket_id,agent_id,db):
    try:
        queue=db.query(ManagerQueue).filter(ManagerQueue.ticket_id==ticket_id).first()
        if not queue:
            raise QueueNotFound()
        queue.agent_id=agent_id
        db.commit()
        db.refresh(queue)
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e
    
def get_manager_queue_by_id(manager_id,db):
    try:
        queue = db.query(ManagerQueue).filter(ManagerQueue.manager_id==manager_id).all()
        return queue
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e