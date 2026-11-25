from src.controllers.errors import HANDLED, to_http
from src.service import ticket as ticket_service
from src.service import attachment as attachment_service
from src.service import connection as live


def raise_ticket(ticket_data, uploads, customer_id, db):
    try:
        files = [attachment_service.read_upload(u) for u in uploads if u.filename]
        ticket = ticket_service.raise_ticket(ticket_data, customer_id, db, files)
    except HANDLED as e:
        raise to_http(e)
    live.push_ticket("ticket_created", ticket)
    return ticket


def assign_agent(agent_id, ticket_id, db):
    try:
        ticket = ticket_service.assign_agent(agent_id, ticket_id, db)
    except HANDLED as e:
        raise to_http(e)
    live.push_ticket("ticket_assigned", ticket)
    return ticket


def re_assign_agent(agent_id, ticket_id, db, actor=None):
    try:
        previous_agent_id = ticket_service.get_ticket_by_id(ticket_id, db).assigned_to
        ticket = ticket_service.re_assign_agent(agent_id, ticket_id, db, actor)
    except HANDLED as e:
        raise to_http(e)
    live.push_ticket("ticket_reassigned", ticket, removed_from=[previous_agent_id])
    return ticket


def change_status(ticket_id, status, agent_id, db):
    try:
        ticket = ticket_service.change_status(ticket_id, status, agent_id, db)
    except HANDLED as e:
        raise to_http(e)
    live.push_ticket("ticket_updated", ticket)
    return ticket


def escalate(ticket_id, priority, db):
    try:
        ticket = ticket_service.escalate(ticket_id, priority, db)
    except HANDLED as e:
        raise to_http(e)
    live.push_ticket("ticket_updated", ticket)
    return ticket


def change_priority(ticket_id, agent_id, data, db):
    try:
        ticket = ticket_service.change_priority(ticket_id, agent_id, data, db)
    except HANDLED as e:
        raise to_http(e)
    live.push_ticket("ticket_updated", ticket)
    return ticket


def get_all_tickets(customer_id, db):
    try:
        return ticket_service.get_all_tickets(customer_id, db)
    except HANDLED as e:
        raise to_http(e)


def get_ticket_detail(ticket_id, user, db):
    try:
        return ticket_service.get_ticket_detail(ticket_id, user, db)
    except HANDLED as e:
        raise to_http(e)


def get_attachment_url(doc_id, user, db):
    try:
        return ticket_service.get_attachment_url(doc_id, user, db)
    except HANDLED as e:
        raise to_http(e)

def unassign_agent(ticket_id, db):
    try:
        previous_agent_id = ticket_service.get_ticket_by_id(ticket_id, db).assigned_to
        ticket = ticket_service.unassign_agent(ticket_id, db)
    except HANDLED as e:
        raise to_http(e)
    live.push_ticket("ticket_updated", ticket, removed_from=[previous_agent_id])
    return ticket