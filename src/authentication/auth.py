from pwdlib import PasswordHash
from datetime import datetime,timedelta
from src.utils.config import settings
import jwt
from fastapi.security import OAuth2PasswordBearer
from src.db.session import get_db
from src.service import user as user_service
from fastapi import Depends,HTTPException,status
from src.models.user import User
from sqlalchemy.orm import Session

password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer("/login")

def hash_password(password:str):
    return password_hash.hash(password)

def verify_password(plain:str,hashed_password:str):
    return password_hash.verify(plain,hashed_password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY.get_secret_value(), algorithm=settings.algorithm)
    return encoded_jwt

def verify_token(token: str):
    payload = jwt.decode(token, settings.SECRET_KEY.get_secret_value(), algorithms=[settings.algorithm])
    return payload.get("sub") 

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    user_id=verify_token(token)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = user_service.get_user_by_id(user_id,db)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

def require_role(required_role: list[str]):
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role not in required_role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
        return current_user
    return role_checker




