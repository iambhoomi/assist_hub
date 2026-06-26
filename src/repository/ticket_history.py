from src.models.ticket_history import TicketHistory
from src.exceptions.exceptions import RepositoryError
from sqlalchemy.exc import SQLAlchemyError

def create_ticket_history(data,db):
    try:
        history = TicketHistory(
            ticket_id=data["ticket_id"],
            customer_id= data["customer_id"],
            action_performed=data["action_performed"],
            current_status=data["current_status"],
            created_at=data["created_at"],
            updated_at=data["updated_at"],
            agent_id = data["agent_id"],
            previous_status=data["previous_status"],
            resolved_at = data["resolved_at"]
        )
        db.add(history)
        db.commit()
        db.refresh(history)
        return history
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e

def get_last_ticket_history_by_id(ticket_id,db):
    try:
        history = db.query(TicketHistory).filter(TicketHistory.ticket_id==ticket_id).order_by(TicketHistory.id.desc()).first()
        return history
    except SQLAlchemyError as e:
        raise RepositoryError(f"{e}") from e
def get_ticket_history(ticket_id,db):
    try:
        history = db.query(TicketHistory).filter(TicketHistory.ticket_id==ticket_id).all()
        return history
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e

def add_ticket_history(data,db):
    try:
        history = get_ticket_history(data["ticket_id"],db)
        history.action_performed = data["action_performed"]
        history.previous_status= data["previous_status"]
        history.current_status = data["current_status"]
        history.updated_at = data["updated_at"]
        db.commit()
        db.refresh(history)
        return history
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e

def get_customer_history(customer_id:int,db):
    try:
        tickets = db.query(TicketHistory).filter(TicketHistory.customer_id==customer_id).all()
        return tickets
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e

    