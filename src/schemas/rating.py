from pydantic import BaseModel,Field,field_validator
from src.schemas.base_response import BaseResponse

class RatingRequest(BaseModel):
    stars : int = Field(...,gt=0,lt=6)
    comment : str

    @field_validator("comment")
    @classmethod
    def validate_comment(cls, n: str) ->str:
        n = n.strip()
        if not n:
            raise ValueError("Comment cannot be empty")
        return n
    
class RatingResponse(BaseResponse):
    rating_id:int