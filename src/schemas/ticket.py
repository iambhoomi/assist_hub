from pydantic import BaseModel,field_validator
from src.schemas.base_response import BaseResponse
from src.models.ticket import CategoryEnum
from src.models.ticket import PriorityEnum

class TicketRaise(BaseModel):
    description: str
    category : CategoryEnum

    @field_validator("description")
    @classmethod
    def validate_desc(cls, n: str) ->str:
        n = n.strip()
        if not n:
            raise ValueError("Name cannot be empty")
        return n

class RaiseResponse(BaseResponse):
    ticket_id :int
    mail_response :dict
 
class PriorityChange(BaseModel):
    priority:PriorityEnum
