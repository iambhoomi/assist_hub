from src.controllers.errors import HANDLED, to_http
from src.service import agent_queue as agent_queue_service
from src.service import ticket as ticket_service
from src.service import connection as live


def get_agent_queue(agent_id, db):
    try:
        return agent_queue_service.get_agent_queue(agent_id, db)
    except HANDLED as e:
        raise to_http(e)


def pick_a_ticket_from_queue(agent_id, ticket_id, db):
    try:
        queue = agent_queue_service.pick_a_ticket_from_queue(agent_id, ticket_id, db)
        ticket = ticket_service.get_ticket_by_id(ticket_id, db)
    except HANDLED as e:
        raise to_http(e)
    live.push_ticket("ticket_updated", ticket)
    return queue