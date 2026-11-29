import secrets
import string

from sqlalchemy.orm import Session

from src.repository import user as user_repo
from src.service import mail_service as mail_service
from src.authentication.auth import verify_password
from src.schemas.user import AgentOut, MeOut
from src.models.user import RoleEnum
from src.exceptions.user import UserAlreadyExists, UserNotFound, InvalidUser
from src.exceptions.exceptions import RepositoryError, ServiceError
from src.utils.logger import logger


def _temp_password(length: int = 12) -> str:
    """Random password that always has an uppercase letter, a lowercase letter and a number."""
    pools = [string.ascii_uppercase, string.ascii_lowercase, string.digits]
    chars = [secrets.choice(p) for p in pools] + [secrets.choice("".join(pools)) for _ in range(length - 3)]
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def _register(name, email, password, role, profile, db: Session):
    try:
        if user_repo.get_user_by_email(email, db):
            logger.info("registration rejected: email already in use (role=%s)", role.value)
            raise UserAlreadyExists()
        user = user_repo.create_user(name, email, password, role, db, profile)
    except RepositoryError as e:
        raise ServiceError("We couldn't create the account. Please try again.") from e
    logger.info("user registered id=%s role=%s", user.id, role.value)
    return user


def customer_signup(data, db: Session):
    return _register(data.name, data.email, data.password, RoleEnum.CUSTOMER,
                     {"phone": data.phone, "city": data.city}, db)


def create_agent(data, db: Session):
    """The manager never sees the password: it is generated here and emailed to the agent."""
    temp = _temp_password()
    user = _register(data.name, data.email, temp, RoleEnum.AGENT,
                     {"phone": data.phone, "team": data.team, "must_change_password": True}, db)
    mail_service.agent_invite(user, temp)
    return user


def get_user_by_email(email: str, db: Session):
    try:
        return user_repo.get_user_by_email(email, db)
    except RepositoryError as e:
        raise ServiceError("Can't fetch user right now.") from e


def get_user_by_id(user_id, db: Session):
    """Returns None if missing, because sign-in decides what 'missing' means."""
    try:
        return user_repo.get_user_by_id(user_id, db)
    except RepositoryError as e:
        raise ServiceError("Can't fetch user right now.") from e


def get_user_or_404(user_id: int, db: Session):
    user = get_user_by_id(user_id, db)
    if user is None:
        raise UserNotFound()
    return user


def get_role_by_id(user_id, db: Session):
    user = get_user_by_id(user_id, db)
    return user.role if user else None


def get_all_agents(db: Session) -> list[AgentOut]:
    try:
        agents = user_repo.get_all_agents(db)
        profiles = user_repo.get_profiles([a.id for a in agents], db)
    except RepositoryError as e:
        raise ServiceError("Can't fetch agents right now.") from e
    result = []
    for a in agents:
        p = profiles.get(a.id)
        result.append(AgentOut(id=a.id, name=a.name, email=a.email, role=a.role,
                               phone=p.phone if p else None, team=p.team if p else None))
    return result


def get_me(user, db: Session) -> MeOut:
    try:
        p = user_repo.get_profile(user.id, db)
    except RepositoryError as e:
        raise ServiceError("Can't load your profile right now.") from e
    return MeOut(id=user.id, name=user.name, email=user.email, role=user.role,
                 phone=p.phone if p else None, city=p.city if p else None, team=p.team if p else None,
                 must_change_password=bool(p.must_change_password) if p else False)


def change_password(user, data, db: Session) -> None:
    if not verify_password(data.current_password, user.password):
        logger.warning("password change rejected: wrong current password user_id=%s", user.id)
        raise InvalidUser("Your current password is incorrect.")
    if data.new_password == data.current_password:
        raise InvalidUser("Choose a new password that's different from your current one.")
    try:
        user_repo.set_password(user.id, data.new_password, db)
    except RepositoryError as e:
        raise ServiceError("We couldn't update your password. Please try again.") from e
    logger.info("password changed user_id=%s", user.id)


def update_profile(user, data, db: Session) -> MeOut:
    try:
        user_repo.update_profile(user.id, data.phone, data.city, db)
    except RepositoryError as e:
        raise ServiceError("We couldn't save your profile. Please try again.") from e
    return get_me(user, db)