from src.repository import user as user_repo
from src.schemas.user import SignupRequest
from src.exceptions.user import UserAlreadyExists
from src.exceptions.exceptions import RepositoryError,ServiceError

def customer_signup(customer_data:SignupRequest,db):
    try:
        user = get_user_by_email(customer_data.email,db)
        if not user:
            return user_repo.customer_register(customer_data,db)
        else:
            raise UserAlreadyExists()
    except RepositoryError as e:
        raise ServiceError(f"Can't register user as {e}")
    
def get_user_by_email(email:str,db):
    return user_repo.get_user_by_email(email,db)
    
def create_agent(agent_data:SignupRequest,db):
    try:
        user = get_user_by_email(agent_data.email,db)
        if not user:
            return user_repo.create_agent(agent_data,db)
        else:
            raise UserAlreadyExists()
    except RepositoryError as e:
        raise ServiceError(f"Can't register agent as {e}")
        
def get_role_by_id(customer_id,db):
    user =user_repo.get_user_by_id(customer_id,db)
    return user.role

def get_user_by_id(user_id,db):
    try:
        return user_repo.get_user_by_id(user_id,db)
    except RepositoryError as e:
        raise ServiceError(f"Can't fetch user as {e}")
        
def get_all_agents(db):
    try:
        return user_repo.get_all_agents(db)
    except RepositoryError as e:
        raise ServiceError(f"Can't fetch agents as {e}")