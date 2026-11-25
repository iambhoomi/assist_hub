"""Live push over WebSockets. Sync code calls push(); delivery happens on the event loop."""

import asyncio
import json

from fastapi import WebSocket
from src.schemas.ticket import ticket_out

from src.utils.logger import logger


class ConnectionManager:
    def __init__(self):
        self._conns: dict[WebSocket, tuple[int, str]] = {}
        self._loop: asyncio.AbstractEventLoop | None = None

    def register(self, ws: WebSocket, user_id: int, role: str) -> None:
        self._loop = asyncio.get_running_loop()
        self._conns[ws] = (user_id, role)
        logger.info("ws connected user_id=%s role=%s (open=%s)", user_id, role, len(self._conns))

    def unregister(self, ws: WebSocket) -> None:
        if self._conns.pop(ws, None):
            logger.info("ws disconnected (open=%s)", len(self._conns))

    def push(self, payload: dict, user_ids=(), managers: bool = False) -> None:
        """Safe to call from normal (threadpool) code. Never raises."""
        loop = self._loop
        if loop is None or not self._conns:
            return
        try:
            asyncio.run_coroutine_threadsafe(self._deliver(payload, set(user_ids), managers), loop)
        except Exception:
            logger.exception("ws push failed")

    async def _deliver(self, payload: dict, user_ids: set, managers: bool) -> None:
        targets = [ws for ws, (uid, role) in list(self._conns.items())
                   if uid in user_ids or (managers and role == "manager")]
        if not targets:
            return
        text = json.dumps(payload, default=str)
        await asyncio.gather(*(self._send(ws, text) for ws in targets))

    async def _send(self, ws: WebSocket, text: str) -> None:
        try:
            await asyncio.wait_for(ws.send_text(text), timeout=5)
        except Exception:
            self.unregister(ws)


hub = ConnectionManager()


def push_ticket(event: str, ticket, removed_from=()) -> None:
    """Sends the ticket to managers, its customer and its current agent.
    Agents it was moved away from get ticket_removed instead."""
    try:
        data = ticket_out(ticket).model_dump(mode="json")
        ids = {ticket.customer_id}
        if ticket.assigned_to:
            ids.add(ticket.assigned_to)
        hub.push({"type": event, "ticket": data}, user_ids=ids, managers=True)
        gone = {i for i in removed_from if i and i not in ids}
        if gone:
            hub.push({"type": "ticket_removed", "ticket_id": ticket.id}, user_ids=gone)
    except Exception:
        logger.exception("push_ticket failed event=%s", event)


def push_message(ticket, msg) -> None:
    try:
        ids = {ticket.customer_id, ticket.assigned_to} - {None}
        hub.push({"type": "message", "ticket_id": ticket.id, "message": msg.model_dump(mode="json")}, user_ids=ids)
    except Exception:
        logger.exception("push_message failed")

def push(payload, user_ids=(), managers=False):
    hub.push(payload, user_ids, managers)


def register(ws, user_id, role):
    hub.register(ws, user_id, role)


def unregister(ws):
    hub.unregister(ws)