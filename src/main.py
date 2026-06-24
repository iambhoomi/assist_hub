from fastapi import FastAPI
from src import models
from src.routers.user import router as user_router
from src.routers.ticket import router as ticket_router
from src.seeding.manager_seeding import seed_manager
app= FastAPI()

@app.on_event("startup")
def startup():
    seed_manager()

def health():
    return{"message":"healthy"}

app.include_router(user_router)
app.include_router(ticket_router)