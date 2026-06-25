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
