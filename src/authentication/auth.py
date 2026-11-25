from datetime import datetime, timedelta, timezone

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError
from pwdlib import PasswordHash
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from src.utils.config import settings
from src.db.session import get_db
from src.models.user import User
from src.models.user_profile import UserProfile

password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("not-a-real-password")  # makes sign-in take the same time for unknown emails

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# a user who must change their password may only call these
PASSWORD_EXEMPT_PATHS = {"/me", "/change_password"}


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(plain: str, hashed_password: str) -> bool:
    return password_hash.verify(plain, hashed_password)


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    to_encode["exp"] = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode(to_encode, settings.SECRET_KEY.get_secret_value(), algorithm=settings.algorithm)


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail, headers={"WWW-Authenticate": "Bearer"})


def decode_token(token: str) -> int:
    """Returns the user id from a token, or raises a clean 401."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY.get_secret_value(), algorithms=[settings.algorithm])
        return int(payload["sub"])
    except ExpiredSignatureError:
        raise _unauthorized("Your session has expired. Please sign in again.")
    except (InvalidTokenError, KeyError, ValueError):
        raise _unauthorized("Invalid authentication token.")


def get_user_from_token(token: str, db: Session) -> User:
    """Shared by the normal API dependency and the WebSocket sign-in."""
    from src.service import user as user_service  # imported here to avoid a circular import

    user = user_service.get_user_by_id(decode_token(token), db)
    if user is None:
        raise _unauthorized("Account no longer exists.")
    return user


def get_current_user(request: Request, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    user = get_user_from_token(token, db)
    if request.url.path not in PASSWORD_EXEMPT_PATHS:
        must_change = db.query(UserProfile.must_change_password).filter(UserProfile.user_id == user.id).scalar()
        if must_change:
            raise HTTPException(status_code=403, detail="Please set a new password before continuing.")
    return user


def require_role(required_role: list[str]):
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in required_role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You don't have permission to do that.")
        return current_user
    return role_checker