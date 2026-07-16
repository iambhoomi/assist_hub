from src.models.ticket import StatusEnum
from datetime import datetime
from src.repository import ticket_history as ticket_history_repo
from src.schemas.ticket import TicketRaise
from src.repository import ticket as ticket_repo
from src.repository import user as user_repo
from src.exceptions.ticket_history import NoTicketHistoryFound
from src.exceptions.exceptions import RepositoryError,ServiceError
from src.exceptions.ticket import TicketNotFound
from sqlalchemy.orm import Session
from src.models.ticket import StatusEnum

def create_ticket_history(data,db):
    try:
        return ticket_history_repo.create_ticket_history(data,db)
    except RepositoryError as e:
        raise ServiceError(f"Can't add ticket history {e}")

def get_ticket_history_by_id(ticket_id,db):
    try:
        return ticket_history_repo.get_last_ticket_history_by_id(ticket_id,db)
    except RepositoryError as e:
        raise ServiceError(f"Can't get ticket history {e}") 
     
def get_ticket_history(ticket_id,user_id,db):
    try:
        ticket = ticket_repo.get_ticket_by_id(ticket_id,db)
        if ticket.assigned_to != user_id:
            return "Not authorised to view this"
        
        return ticket_history_repo.get_ticket_history(ticket_id,db)
    except RepositoryError as e:
        raise ServiceError(f"Can't get ticket history {e}")  
    
    
# def add_ticket_history(agent_id,ticket_id,status,action_performed,db):
#     try:
#         history = get_ticket_history(ticket_id,db)
#         if not history:
#             raise NoTicketHistoryFound()
#         data={
#             "ticket_id":ticket_id,
#             "action_performed": action_performed,
#             "previous_status": history.current_status,
#             "current_status":status,
#             "updated_at":datetime.now()
#         }
#         ticket_history_repo.add_ticket_history(data,db)
#     except RepositoryError as e:
#             raise ServiceError(f"Can't add ticket history {e}") 
    
def get_customer_history(customer_id:int,db):
    try:
        tickets = ticket_history_repo.get_customer_history(customer_id,db)
        if not tickets:
            raise TicketNotFound()
        return tickets
    except RepositoryError as e:
        raise ServiceError(f"Can't get ticket history {e}") 
