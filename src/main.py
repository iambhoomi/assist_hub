from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src import models
from src.utils.config import settings
from src.utils.logger import setup_logging
from src.seeding.manager_seeding import seed_manager
from src.seeding.category_seeding import seed_categories
from src.routers.user import router as user_router
from src.routers.login import router as login_router
from src.routers.ticket import router as ticket_router
from src.routers.ticket_history import router as ticket_history_router
from src.routers.queue import router as queue_router
from src.routers.rating import router as rating_router
from src.routers.category import router as categories_router
from src.routers.notification import router as notifications_router
from src.routers.chat import router as chat_router
from src.routers.copilot import router as copilot_router
from src.routers.analytics import router as analytics_router

setup_logging()

app = FastAPI(title="AssistHub")


@app.on_event("startup")
def startup():
    seed_manager()
    seed_categories()


app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, settings.FRONTEND_URL.replace("localhost", "127.0.0.1")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def health():
    return {"message": "healthy"}


app.include_router(user_router)
app.include_router(login_router)
app.include_router(ticket_router)
app.include_router(ticket_history_router)
app.include_router(queue_router)
app.include_router(rating_router)
app.include_router(categories_router)
app.include_router(notifications_router)
app.include_router(chat_router)
app.include_router(copilot_router)
app.include_router(analytics_router)