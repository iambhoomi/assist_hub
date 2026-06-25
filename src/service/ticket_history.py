from src.models.ticket import StatusEnum
from datetime import datetime
from src.repository import ticket_history as ticket_history_repo
from src.schemas.ticket import TicketRaise
from src.repository import ticket as ticket_repo
from src.repository import user as user_repo

def create_ticket_history(ticket_data:TicketRaise,ticket_id,db):
    data ={
        "ticket_id" : ticket_id,
        "customer_id": ticket_data.customer_id,
        "action_performed": "Ticket opened by customer",
        "current_status": StatusEnum.RAISED,
        "created_at": datetime.now(),
        "updated_at":datetime.now()
    }
    return ticket_history_repo.create_ticket_history(data,db)

def get_ticket_history(ticket_id,db):
    return ticket_history_repo.get_ticket_history(ticket_id,db)

def add_ticket_history(agent_id,ticket_id,status,db):
    history = get_ticket_history(ticket_id,db)

    agent = user_repo.get_user_by_id(agent_id,db)
    data={
        "action_performed":f"Agent {agent.name} with email {agent.email} was assigned",
        "previous_status": history.current_status,
        "current_status":status,
        "updated_at":datetime.now()
    }
    ticket_history_repo.add_ticket_history(data,db)
    
def get_customer_history(customer_id:int,db):
    tickets = ticket_history_repo.get_customer_history(customer_id,db)
    return tickets
