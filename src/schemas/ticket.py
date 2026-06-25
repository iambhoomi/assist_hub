from pydantic import BaseModel
from src.schemas.base_response import BaseResponse

class TicketRaise(BaseModel):
    description: str
    customer_id :int

class RaiseResponse(BaseResponse):
    ticket_id :int
    mail_response :dict
