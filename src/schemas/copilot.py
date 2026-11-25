from typing import List, Literal
from pydantic import BaseModel, Field, field_validator


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., max_length=4000)


class CopilotRequest(BaseModel):
    message: str = Field(..., max_length=2000)
    ticket_id: int | None = None  # the ticket the agent has open ("this ticket")
    history: List[ChatTurn] = Field(default_factory=list, max_length=10)

    @field_validator("message")
    @classmethod
    def clean(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Please type a request")
        return v


class CopilotAction(BaseModel):
    tool: str
    ok: bool
    summary: str


class CopilotResponse(BaseModel):
    reply: str
    actions: List[CopilotAction] = []