"""The Copilot's tools. They call the same controllers as the buttons do, so every permission rule and live update is identical."""

from fastapi import HTTPException

from src.controllers import agent_queue as agent_queue_controller
from src.controllers import ticket as ticket_controller
from src.controllers.errors import HANDLED, to_http
from src.models.ticket import StatusEnum
from src.schemas.copilot import CopilotAction, CopilotRequest, CopilotResponse
from src.service import attachment as attachment_service
from src.service import chat as chat_service
from src.service import copilot as copilot_service
from src.service import ticket as ticket_service
from src.utils.logger import logger

ALLOWED_STATUSES = {StatusEnum.IN_PROGRESS, StatusEnum.STUCK, StatusEnum.RESOLVED}


def _v(x):
    return getattr(x, "value", x)


def _ticket_context(user, db, ticket_id):
    t = ticket_service.get_ticket_for_user(ticket_id, user, db)  # an agent only gets their own tickets
    convo = chat_service.get_messages(ticket_id, user, db)[-15:]
    docs = attachment_service.list_documents(ticket_id, db)
    return {"ok": True,
            "ticket": {"id": t.id, "status": _v(t.status), "priority": _v(t.priority), "category": t.category_name,
                       "description": t.description, "customer": t.users.name if t.users else None},
            "attachments": [d.filename for d in docs],
            "conversation": [{"from": m.sender_role, "name": m.sender_name, "text": m.message[:500]} for m in convo]}


def _customer_summary(customer, user, db):
    tickets = ticket_service.get_all_tickets(customer.id, db)
    return {"ok": True, "customer": customer.name, "email": customer.email, "total_tickets": len(tickets),
            "open_tickets": sum(1 for x in tickets if x.status != StatusEnum.RESOLVED),
            "tickets": [{"id": x.id, "status": _v(x.status), "priority": _v(x.priority), "category": x.category_name,
                         "description": (x.description or "")[:150], "assigned_to_you": x.assigned_to == user.id}
                        for x in tickets[:20]]}


def _customer_context(user, db, ticket_id):
    t = ticket_service.get_ticket_for_user(ticket_id, user, db)
    return _customer_summary(t.users, user, db)


def _find_customer(user, db, query):
    found = ticket_service.find_customers_for_agent(user.id, str(query), db)
    if not found:
        return {"ok": False, "error": f'No customer matching "{query}" has a ticket assigned to you.'}
    if len(found) > 1:
        return {"ok": False, "error": "More than one customer matches: " + ", ".join(f"{c.name} ({c.email})" for c in found) + ". Ask which one."}
    return _customer_summary(found[0], user, db)


def _change_status(user, db, ticket_id, status):
    level = StatusEnum(str(status).lower())
    if level not in ALLOWED_STATUSES:
        return {"ok": False, "error": "You can only set in progress, stuck or resolved."}
    if level == StatusEnum.IN_PROGRESS:
        agent_queue_controller.pick_a_ticket_from_queue(user.id, ticket_id, db)
    else:
        ticket_controller.change_status(ticket_id, level, user.id, db)
    return {"ok": True, "message": f"Ticket #{ticket_id} is now {level.value.replace('_', ' ')}."}


def _executor(user, db):
    def run(name, args):
        try:
            if name == "find_customer":
                return _find_customer(user, db, args["query"])
            tid = int(args["ticket_id"])
            if name == "get_ticket_context":
                return _ticket_context(user, db, tid)
            if name == "get_customer_context":
                return _customer_context(user, db, tid)
            if name == "change_status":
                return _change_status(user, db, tid, args["status"])
            return {"ok": False, "error": f"Unknown tool {name}."}
        except HTTPException as e:
            return {"ok": False, "error": e.detail}
        except HANDLED as e:
            return {"ok": False, "error": to_http(e).detail}
        except (KeyError, TypeError, ValueError):
            return {"ok": False, "error": "Invalid tool arguments."}
    return run


def call_copilot(data: CopilotRequest, user, db) -> CopilotResponse:
    system = copilot_service.system_prompt(user.name, data.ticket_id)
    history = [t.model_dump() for t in data.history]
    try:
        reply, executed = copilot_service.run(system, history, data.message, _executor(user, db))
    except HANDLED as e:
        raise to_http(e)
    actions = [CopilotAction(tool=c["tool"], ok=bool(c["result"].get("ok")),
                             summary=c["result"].get("message") or c["result"].get("error") or "")
               for c in executed if c["tool"] in copilot_service.WRITE_TOOLS]
    logger.info("copilot user_id=%s ticket_id=%s tools=%s", user.id, data.ticket_id, [c["tool"] for c in executed])
    return CopilotResponse(reply=reply, actions=actions)