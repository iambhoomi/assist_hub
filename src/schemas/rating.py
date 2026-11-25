from typing import List
from pydantic import BaseModel, ConfigDict, Field, field_validator
from src.schemas.base_response import BaseResponse


class RatingRequest(BaseModel):
    stars: int = Field(..., ge=1, le=5, description="1 to 5")
    comment: str | None = Field(default=None, max_length=1000)

    @field_validator("comment")
    @classmethod
    def clean_comment(cls, v):
        v = (v or "").strip()
        return v or None


class RatingResponse(BaseResponse):
    rating_id: int


class RatingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ticket_id: int
    stars: int
    comments: str | None = None


class RatingDetail(RatingOut):
    customer_name: str | None = None
    agent_name: str | None = None

    @classmethod
    def from_rating(cls, r):
        t = r.ticket
        return cls(
            id=r.id, ticket_id=r.ticket_id, stars=r.stars, comments=r.comments,
            customer_name=t.users.name if t and t.users else None,
            agent_name=t.assignee.name if t and t.assignee else None,
        )


class RatingListResponse(BaseResponse):
    average: float | None = None
    ratings: List[RatingDetail]