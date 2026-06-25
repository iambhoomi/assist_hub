from src.schemas.base_response import BaseResponse
from pydantic import BaseModel,EmailStr,field_validator,Field
import re

class SignupResponse(BaseResponse):
    user_id :int

class SignupRequest(BaseModel):
    name : str = Field(...,min_length=2,description="Enter your full name")
    email : EmailStr
    password : str 

    @field_validator("name")
    @classmethod
    def validate_name(cls, n: str) ->str:
        n = n.strip()
        if not n:
            raise ValueError("Name cannot be empty")
        return n
    
    @field_validator("password")
    @classmethod
    def validate_password(cls,value) ->str:
        if not re.search(r"[A-Z]",value):
            raise ValueError("Password should have at least 1 upper case character")
        if not re.search(r"[a-z]",value):
            raise ValueError("Password should have at least 1 lower case character")
        if not re.search(r"[0-9]",value):
            raise ValueError("Password should have at least 1 numerical char")
        return value

    

