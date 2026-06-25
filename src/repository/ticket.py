from src.schemas.ticket import TicketRaise
from src.models.ticket import Ticket,StatusEnum,PriorityEnum

def raise_ticket(ticket_data : TicketRaise,db):
    ticket = Ticket(description=ticket_data.description,
                    status=StatusEnum.RAISED,
                    customer_id = ticket_data.customer_id,
                    priority = PriorityEnum.LOW)
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket

def assign_agent(agent_id:int,ticket_id:int,db):
    ticket = db.query(Ticket).filter(Ticket.id==ticket_id).first()
    ticket.assigned_to = agent_id
    ticket.status = StatusEnum.ASSIGNED
    db.commit()
    db.refresh(ticket)
    return ticket

def get_ticket_by_id(ticket_id,db):
    ticket = db.query(Ticket).filter(Ticket.id==ticket_id).first()
    return ticket

def change_status(ticket_id,status,db):
    ticket= get_ticket_by_id(ticket_id,db)
    allowed = {
        "raised":["assigned"],
        "assigned":["in_progress"],
        "in_progress":["resolved","reassigned","stuck"],
        "reassigned":["resolved","stuck"]
    }
    curr_status = ticket.status
    if status not in allowed[curr_status]:
        return{
            "status":"can't change"
        }
    else:
        ticket.status=status
        db.commit()
        db.refresh(ticket)
        return ticket

def escalate(ticket_id,priority,db):
    ticket = get_ticket_by_id(ticket_id,db)
    ticket.priority = priority
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    print(ticket.status)
    print(ticket.priority)
    return ticket

def get_all_tickets(customer_id,db):
    tickets = db.query(Ticket).filter(Ticket.customer_id==customer_id).all()
    return tickets