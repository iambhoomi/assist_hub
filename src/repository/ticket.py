from src.schemas.ticket import TicketRaise
from src.models.ticket import Ticket,StatusEnum,PriorityEnum
from src.exceptions.exceptions import RepositoryError
from sqlalchemy.exc import SQLAlchemyError
from src.exceptions.ticket import TransitionNotAllowed,TicketNotFound,TicketResolved
from src.repository import ticket_history as ticket_history_repo
from datetime import datetime

def raise_ticket(ticket_data : TicketRaise,db):
    try:
        ticket = Ticket(description=ticket_data.description,
                        status=StatusEnum.RAISED,
                        customer_id = ticket_data.customer_id,
                        priority = PriorityEnum.LOW,
                        category=ticket_data.category)
        db.add(ticket)
        db.commit()
        db.refresh(ticket)
        return ticket
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e

def assign_agent(agent_id:int,ticket_id:int,db):
    try:
        ticket = get_ticket_by_id(ticket_id,db)
        if not ticket:
            raise TicketNotFound()
        ticket.assigned_to = agent_id
        ticket.status = StatusEnum.ASSIGNED
        db.commit()
        db.refresh(ticket)
        return ticket
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e

def get_ticket_by_id(ticket_id,db):
    ticket = db.query(Ticket).filter(Ticket.id==ticket_id).first()
    return ticket

def change_status(ticket_id,status,db):
    try:
        ticket= get_ticket_by_id(ticket_id,db)
        if not ticket:
            raise TicketNotFound()
        allowed = {
            "raised":["assigned"],
            "assigned":["in_progress"],
            "in_progress":["resolved","reassigned","stuck"],
            "reassigned":["resolved","stuck"]
        }
        if ticket.status == StatusEnum.RESOLVED:
            raise TicketResolved()
        curr_status = ticket.status
        if status not in allowed[curr_status]:
            raise TransitionNotAllowed()
        else:
            ticket.status=status
            db.commit()
            db.refresh(ticket)
            if ticket.status == StatusEnum.RESOLVED:
                resolved_at = datetime.now()
                ticket_history_repo.change_history(ticket_id,resolved_at)
            return ticket

    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e
    
def escalate(ticket_id,priority,db):
    try:
        ticket = get_ticket_by_id(ticket_id,db)
        if not ticket:
            raise TicketNotFound()
        ticket.priority = priority
        db.add(ticket)
        db.commit()
        db.refresh(ticket)
        print(ticket.status)
        print(ticket.priority)
        return ticket
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e

def get_all_tickets(customer_id,db):
    try:
        tickets = db.query(Ticket).filter(Ticket.customer_id==customer_id).all()
        return tickets
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{e}") from e