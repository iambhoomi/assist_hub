from src.schemas.base_response import BaseResponse
from pydantic import BaseModel,EmailStr

class SignupResponse(BaseResponse):
    user_id :int

class SignupRequest(BaseModel):
    name : str
    email : EmailStr
    password : str



