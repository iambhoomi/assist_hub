from src.controllers.errors import HANDLED, to_http
from src.service import ticket_history as ticket_history_service


def get_ticket_history(ticket_id, current_user, db):
    try:
        return ticket_history_service.get_ticket_history(ticket_id, current_user, db)
    except HANDLED as e:
        raise to_http(e)


def get_customer_history(customer_id, current_user, db):
    try:
        return ticket_history_service.get_customer_history(customer_id, current_user, db)
    except HANDLED as e:
        raise to_http(e)