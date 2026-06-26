from src.repository import agent_queue as agent_queue_repo
from src.service import user as user_service
from src.exceptions.exceptions import RepositoryError,ServiceError
from src.exceptions.user import UserNotFound,InvalidUser
from src.models.user import RoleEnum
from src.service import ticket as ticket_service
from src.exceptions.queue import NotAssigned
from src.models.ticket import StatusEnum
from src.exceptions.queue import QueueNotFound

def add_to_queue(agent_id,ticket_id,status,db):
        return agent_queue_repo.add_to_queue(agent_id,ticket_id,status,db)

def get_agent_queue(agent_id,db):
        try:
                agent = user_service.get_user_by_id(agent_id,db)
                if not agent:
                        raise UserNotFound()
                if agent.role != RoleEnum.AGENT:
                        raise InvalidUser()
                return agent_queue_repo.get_agent_queue_by_id(agent_id,db)
        except RepositoryError as e:
                raise ServiceError(f"Can't get agent queue as{str(e)}")  
        
def change_status_queue(ticket_id,status,db):
        try:
                return agent_queue_repo.change_status_queue(ticket_id,status,db)
        except RepositoryError as e:
                raise ServiceError(f"Can't change status as {str(e)}")  


def pick_a_ticket_from_queue(agent_id,ticket_id,db):
        try:
                ticket = ticket_service.get_ticket_by_id(ticket_id,db)
                queue= agent_queue_repo.pick_a_ticket_from_queue(ticket_id,db)
                ticket.status = StatusEnum.IN_PROGRESS
                db.commit()
                db.refresh(ticket)
                return queue
        except RepositoryError as e:
                raise ServiceError(f"Can't pick a ticket {e}")  

def remove_from_queue(ticket_id:int,agent_id,db):
        try:
                queue = agent_queue_repo.remove_from_queue(ticket_id,agent_id,db)
                if not queue :
                        raise QueueNotFound()
                return queue
        
        except RepositoryError as e:
                raise ServiceError(f"Can't remove from queue as {e}")  