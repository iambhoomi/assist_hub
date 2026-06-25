from src.repository import user as user_repo
from src.schemas.user import SignupRequest

def customer_signup(customer_data:SignupRequest,db):
    return user_repo.customer_register(customer_data,db)

def get_user_by_email(email:str,db):
    return user_repo.get_user_by_email(email,db)

def create_agent(agent_data:SignupRequest,db):
    return user_repo.create_agent(agent_data,db)
        
def get_role_by_id(customer_id,db):
    user =user_repo.get_user_by_id(customer_id,db)
    return user.role
