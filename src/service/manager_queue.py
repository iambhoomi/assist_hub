from src.repository import manager_queue as manager_queue_repo
from src.service import user as user_service
from src.exceptions.exceptions import RepositoryError,ServiceError
from src.exceptions.user import UserNotFound,InvalidUser
from src.models.user import RoleEnum




def add_to_queue(ticket_id,customer_id,db):
    return manager_queue_repo.add_to_queue(ticket_id,customer_id,db)

def escalate(ticket_id,db):
    return manager_queue_repo.escalate(ticket_id,db)

def add_agent(ticket_id,agent_id,db):
    return manager_queue_repo.add_agent(ticket_id,agent_id,db)

def get_manager_queue(manager_id,db):
        try:
                manager = user_service.get_user_by_id(manager_id,db)
                if not manager:
                        raise UserNotFound()
                if manager.role != RoleEnum.MANAGER:
                        raise InvalidUser()
                return manager_queue_repo.get_manager_queue_by_id(manager_id,db)
        except RepositoryError as e:
                raise ServiceError(f"Can't get agent queue as{str(e)}")

