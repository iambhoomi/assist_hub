from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from src.schemas.base_response import BaseResponse
from src.models.user import RoleEnum
from src.utils.validators import clean_name, clean_phone, clean_label, check_password


class SignupRequest(BaseModel):
    """Customer self sign-up."""
    name: str = Field(..., min_length=2, max_length=100, description="Your full name, letters only")
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    phone: str | None = Field(default=None, description="Optional, for example +91 98765 43210")
    city: str | None = Field(default=None, max_length=100)

    @field_validator("name")
    @classmethod
    def _name(cls, v):
        return clean_name(v)

    @field_validator("email")
    @classmethod
    def _email(cls, v):
        return v.strip().lower()

    @field_validator("password")
    @classmethod
    def _password(cls, v):
        return check_password(v)

    @field_validator("phone")
    @classmethod
    def _phone(cls, v):
        return clean_phone(v)

    @field_validator("city")
    @classmethod
    def _city(cls, v):
        return clean_label(v, "City", 100)


class AgentCreateRequest(BaseModel):
    """Manager invites an agent. The system generates and emails the temporary password."""
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone: str | None = None
    team: str = Field(..., description="For example Billing, Delivery or Technical")

    @field_validator("name")
    @classmethod
    def _name(cls, v):
        return clean_name(v)

    @field_validator("email")
    @classmethod
    def _email(cls, v):
        return v.strip().lower()

    @field_validator("phone")
    @classmethod
    def _phone(cls, v):
        return clean_phone(v)

    @field_validator("team")
    @classmethod
    def _team(cls, v):
        v = clean_label(v, "Team", 40)
        if not v:
            raise ValueError("Enter the agent's team, for example Billing")
        return v


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=128)
    new_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def _password(cls, v):
        return check_password(v)


class ProfileUpdate(BaseModel):
    phone: str | None = None
    city: str | None = Field(default=None, max_length=100)

    @field_validator("phone")
    @classmethod
    def _phone(cls, v):
        return clean_phone(v)

    @field_validator("city")
    @classmethod
    def _city(cls, v):
        return clean_label(v, "City", 100)


class SignupResponse(BaseResponse):
    user_id: int


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    role: RoleEnum


class MeOut(UserOut):
    phone: str | None = None
    city: str | None = None
    team: str | None = None
    must_change_password: bool = False


class AgentOut(UserOut):
    phone: str | None = None
    team: str | None = None