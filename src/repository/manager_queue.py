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
        print(f"Inside manager queue repo : {queue.agent_id} passed agent id :{agent_id}")
        return queue
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e
    
def get_manager_queue(db):
    try:
        queue = db.query(ManagerQueue).all()
        return queue
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e