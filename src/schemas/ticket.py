from pydantic import BaseModel
from src.schemas.base_response import BaseResponse
from src.models.ticket import CategoryEnum

class TicketRaise(BaseModel):
    description: str
    customer_id :int
    category : CategoryEnum

class RaiseResponse(BaseResponse):
    ticket_id :int
    mail_response :dict

