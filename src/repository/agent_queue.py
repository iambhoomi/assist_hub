from src.models.agent_queue import AgentQueue,AgentStatus
from src.repository import ticket as ticket_repo
from src.exceptions.exceptions import RepositoryError
from sqlalchemy.exc import SQLAlchemyError
from src.exceptions.queue import QueueNotFound
def add_to_queue(agent_id,ticket_id,status,db):
    try:
        ticket= ticket_repo.get_ticket_by_id(ticket_id,db)
        if ticket:
            status = ticket.status
        queue = AgentQueue(ticket_id=ticket_id,
                                agent_id = agent_id,
                                ticket_status=status,
                                agent_status = AgentStatus.ASSIGNED)
        print(queue.ticket_status)
        db.add(queue)
        db.commit()
        db.refresh(queue)
        return queue
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e

def get_agent_queue_by_id(agent_id,db):
    try:
        queue = db.query(AgentQueue).filter(AgentQueue.agent_id==agent_id).all()
        return queue
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e

def get_agent_queue_by_ticket_id(ticket_id,db):
    queue = db.query(AgentQueue).filter(AgentQueue.ticket_id==ticket_id).first()
    return queue

def change_status_queue(ticket_id,status,db):
        try:
            queue = get_agent_queue_by_ticket_id(ticket_id,db)
            print(queue)
            print(queue.ticket_status)
            queue.ticket_status = status
            db.commit()
            db.refresh(queue)
            return queue

        except SQLAlchemyError as e:
            db.rollback()
            raise RepositoryError(f"{e}") from e

def pick_a_ticket_from_queue(ticket_id,db):
    try:
        queue = db.query(AgentQueue).filter(AgentQueue.ticket_id==ticket_id).first()
        if not queue:
            raise QueueNotFound()
        queue.agent_status = AgentStatus.WORKING
        db.commit()
        db.refresh(queue)
        return queue
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e

def remove_from_queue(ticket_id,agent_id,db):
    queue = db.query(AgentQueue).filter(AgentQueue.agent_id==agent_id,AgentQueue.ticket_id==ticket_id).first()
    if queue:
        db.delete(queue)
        db.commit()
        return queue
    
