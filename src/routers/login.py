from fastapi import APIRouter,HTTPException,Depends
from fastapi.security import OAuth2PasswordRequestForm
from src.schemas.token import Token
from sqlalchemy.orm import Session
from src.db.session import get_db
from src.authentication.auth import verify_password
from src.service import user as user_service
from src.authentication.auth import create_access_token

router = APIRouter(tags=["login"])

@router.post("/login",response_model = Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Post API for login to get access token"""
    user =user_service.get_user_by_email(form_data.username,db)
    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token = create_access_token(data={"sub": str(user.id),"role": user.role})
    return Token(access_token=access_token)