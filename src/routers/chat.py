import asyncio
import json
from typing import List

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.orm import Session

from src.authentication.auth import get_current_user, get_user_from_token
from src.controllers import chat as chat_controller
from src.db.session import get_db, SessionLocal
from src.models.user import User
from src.schemas.chat import MessageRequest, MessageOut
from src.service.connection import hub
from src.utils.logger import logger

router = APIRouter(tags=["chat"])


@router.get("/tickets/{ticket_id}/messages", response_model=List[MessageOut])
def get_messages(ticket_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Full conversation, oldest first. Customer: own, agent: assigned, manager: any."""
    return chat_controller.get_messages(ticket_id, current_user, db)


@router.post("/tickets/{ticket_id}/messages", response_model=MessageOut, status_code=status.HTTP_201_CREATED)
def send_message(
    ticket_id: int, data: MessageRequest,
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user),
):
    """Customer and assigned agent only, never on a resolved ticket. Pushed live to the other side."""
    return chat_controller.send_message(ticket_id, data.text, current_user, db)


def _authenticate(token: str) -> tuple[int, str]:
    db = SessionLocal()
    try:
        user = get_user_from_token(token, db)
        return user.id, user.role.value
    finally:
        db.close()


async def _close(ws: WebSocket, code: int) -> None:
    try:
        await ws.close(code=code)
    except Exception:
        pass


@router.websocket("/ws")
async def live_socket(websocket: WebSocket):
    """First message must be {"token": "<jwt>"}. After {"type":"ready"} the server pushes events.
    Send the text "ping" now and then to keep the connection alive."""
    await websocket.accept()
    try:
        first = await asyncio.wait_for(websocket.receive_text(), timeout=10)
        token = str(json.loads(first).get("token", ""))
        user_id, role = await run_in_threadpool(_authenticate, token)
    except Exception:
        await _close(websocket, 4401)  # not authenticated
        return

    hub.register(websocket, user_id, role)
    try:
        await websocket.send_text(json.dumps({"type": "ready"}))
        while True:
            if (await websocket.receive_text()) == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        pass
    except Exception:
        logger.exception("ws error user_id=%s", user_id)
    finally:
        hub.unregister(websocket)