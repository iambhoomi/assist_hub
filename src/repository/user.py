from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.models.user import User, RoleEnum
from src.models.user_profile import UserProfile
from src.authentication.auth import hash_password
from src.exceptions.exceptions import RepositoryError
from src.utils.logger import logger


def create_user(name: str, email: str, password: str, role: RoleEnum, db: Session, profile: dict | None = None) -> User:
    """Saves the user and their profile in one go, so you never get one without the other."""
    try:
        user = User(name=name, email=email, password=hash_password(password), role=role)
        db.add(user)
        db.flush()
        if profile is not None:
            db.add(UserProfile(user_id=user.id, **profile))
        db.commit()
        db.refresh(user)
        return user
    except SQLAlchemyError as e:
        db.rollback()
        logger.exception("DB error creating user")
        raise RepositoryError("create_user failed") from e


def get_user_by_email(email: str, db: Session):
    try:
        return db.query(User).filter(func.lower(User.email) == email.strip().lower()).first()
    except SQLAlchemyError as e:
        raise RepositoryError("get_user_by_email failed") from e


def get_user_by_id(user_id, db: Session):
    try:
        return db.query(User).filter(User.id == user_id).first()
    except SQLAlchemyError as e:
        raise RepositoryError("get_user_by_id failed") from e


def get_all_agents(db: Session):
    try:
        return db.query(User).filter(User.role == RoleEnum.AGENT).order_by(User.name).all()
    except SQLAlchemyError as e:
        raise RepositoryError("get_all_agents failed") from e


def get_profile(user_id: int, db: Session):
    try:
        return db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    except SQLAlchemyError as e:
        raise RepositoryError("get_profile failed") from e


def get_profiles(ids: list[int], db: Session) -> dict:
    """Profiles for many users at once, as {user_id: profile}."""
    if not ids:
        return {}
    try:
        return {p.user_id: p for p in db.query(UserProfile).filter(UserProfile.user_id.in_(ids)).all()}
    except SQLAlchemyError as e:
        raise RepositoryError("get_profiles failed") from e


def set_password(user_id: int, new_password: str, db: Session) -> None:
    """Saves the new password and clears the 'must change password' flag."""
    try:
        user = db.query(User).filter(User.id == user_id).first()
        user.password = hash_password(new_password)
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        if profile:
            profile.must_change_password = False
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        logger.exception("DB error setting password user_id=%s", user_id)
        raise RepositoryError("set_password failed") from e


def update_profile(user_id: int, phone: str | None, city: str | None, db: Session) -> None:
    try:
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        if profile is None:  # accounts made before profiles existed
            profile = UserProfile(user_id=user_id)
            db.add(profile)
        profile.phone, profile.city = phone, city
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        logger.exception("DB error updating profile user_id=%s", user_id)
        raise RepositoryError("update_profile failed") from e