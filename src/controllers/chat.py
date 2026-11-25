from src.controllers.errors import HANDLED, to_http
from src.service import chat as chat_service
from src.service import connection as live


def get_messages(ticket_id, user, db):
    try:
        return chat_service.get_messages(ticket_id, user, db)
    except HANDLED as e:
        raise to_http(e)


def send_message(ticket_id, text, user, db):
    try:
        msg, ticket = chat_service.send_message(ticket_id, text, user, db)
    except HANDLED as e:
        raise to_http(e)
    live.push_message(ticket, msg)
    return msg