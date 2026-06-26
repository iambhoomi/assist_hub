from src.models.user import User,RoleEnum
from src.schemas.user import SignupRequest
from src.authentication.auth import hash_password
from sqlalchemy.exc import SQLAlchemyError
from src.exceptions.exceptions import RepositoryError

def customer_register(customer_data:SignupRequest,db):
    try:
        customer = User(name=customer_data.name,
                        email=customer_data.email,
                        password = hash_password(customer_data.password),
                        role=RoleEnum.CUSTOMER)
        db.add(customer)
        db.commit()
        db.refresh(customer)
        return customer
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{str(e)}") from e

def create_agent(agent_data:SignupRequest,db):
    try:
        agent = User(name=agent_data.name,
                        email=agent_data.email,
                        password = hash_password(agent_data.password),
                        role=RoleEnum.AGENT)
        db.add(agent)
        db.commit()
        db.refresh(agent)
        return agent
    except SQLAlchemyError as e:
        db.rollback()
        raise RepositoryError(f"{str(e)}") from e

def get_user_by_email(email,db):
    user = db.query(User).filter(User.email==email).first()
    return user

def get_user_by_id(user_id,db):
    user = db.query(User).filter(User.id==user_id).first()
    return user

def get_all_agents(db):
    try:
        agents = db.query(User).filter(User.role == RoleEnum.AGENT).all()
        return agents
    except SQLAlchemyError as e:
        raise RepositoryError(f"{str(e)}") from e
    