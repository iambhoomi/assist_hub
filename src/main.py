from fastapi import FastAPI
from src import models
from src.routers.user import router as user_router
from src.routers.ticket import router as ticket_router
from src.routers.ticket_history import router as ticket_history_router
from src.routers.queue import router as queue_router
from src.routers.rating import router as rating_router
# from src.routers.chat import router as chat_router
from src.seeding.manager_seeding import seed_manager
from src.routers.login import router as login_router
from src.routers.copilot import router as copilot_router

# from fastapi import WebSocket, WebSocketDisconnect
# from src.service.connection import ConnectionManager

app= FastAPI()

@app.on_event("startup")
def startup():
    seed_manager()

@app.get("/")
def health():
    return{"message":"healthy"}


# manager = ConnectionManager()

# @app.websocket("/communicate")
# async def websocket_endpoint(websocket: WebSocket):
#     await manager.connect(websocket)
#     try:
#         while True:
#             data = await websocket.receive_text()
#             await manager.send_personal_message(f"Received:{data}",websocket)
#     except WebSocketDisconnect:
#         manager.disconnect(websocket)
#         await manager.send_personal_message("Bye!!!",websocket)

app.include_router(user_router)
app.include_router(ticket_router)
app.include_router(ticket_history_router)
app.include_router(queue_router)
app.include_router(rating_router)
app.include_router(login_router)
app.include_router(copilot_router)
