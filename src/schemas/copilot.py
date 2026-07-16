from pydantic import BaseModel

class CopilotRequest(BaseModel):
    ticket_id : int
    agent_id : int 
    customer_id : int
    