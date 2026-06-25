from src.schemas.ticket import TicketRaise
from src.repository import ticket as ticket_repo
from src.service import manager_queue as manager_queue_service
from src.service import mail as mail_service
from src.service import agent_queue as agent_queue_service
from src.service import ticket_history as ticket_history_service
from src.models.ticket import StatusEnum
from src.models.ticket import PriorityEnum
# from src.repository import user as user_repo
from src.models.user import RoleEnum
# from src.exceptions.user import InvalidUser
from src.service import user as user_service

def raise_ticket(ticket_data : TicketRaise,db):
    ticket= ticket_repo.raise_ticket(ticket_data,db)
    manager_queue_service.add_to_queue(ticket.id,ticket.customer_id,db)
    ticket_history_service.create_ticket_history(ticket_data,ticket.id,db)
    mail_content =f"""Ticket raised successfully for 
                        customer id : {ticket_data.customer_id} 
                        ticket :  {ticket.id}"""
    mail_response = mail_service.send_mail(mail_content)

    return {
        "ticket_id":ticket.id,
        "mail_response":mail_response
    }

def assign_agent(agent_id,ticket_id,db):
    ticket = ticket_repo.assign_agent(agent_id,ticket_id,db)
    manager_queue_service.add_agent(ticket_id,agent_id,db)
    status = StatusEnum.ASSIGNED
    agent_queue_service.add_to_queue(agent_id,ticket_id,status,db)
    ticket_history_service.add_ticket_history(agent_id,ticket.id,status,db)

    mail_content =f"""Agent assigned successfully for 
                        agent id : {agent_id} 
                        ticket :  {ticket_id}"""
    mail_response = mail_service.send_mail(mail_content)

    return {
        "ticket_id":ticket.id,
        "mail_response":mail_response
    }

def get_ticket_by_id(ticket_id,db):
    return ticket_repo.get_ticket_by_id(ticket_id,db)

def change_status(ticket_id,status,db):
    ticket = get_ticket_by_id(ticket_id,db)
    ticket_status =ticket_repo.change_status(ticket_id,status,db)
    agent_queue_service.add_to_queue(ticket.assigned_to,ticket_id,status,db)
    ticket_history_service.add_ticket_history(ticket.assigned_to,ticket_id,status,db)
    return ticket_status

def escalate(ticket_id,priority,db):
    ticket = ticket_repo.escalate(ticket_id,priority,db)
    agent_id= ticket.agent_id
    manager_queue_service.add_agent(ticket_id,agent_id,db)
    if priority==PriorityEnum.HIGH:
        manager_queue_service.escalate(ticket_id,db)
    return ticket

def get_all_tickets(customer_id:int,db):
    role = user_service.get_role_by_id(customer_id,db)
    # if role != RoleEnum.CUSTOMER:
    #     raise InvalidUser
    tickets = ticket_repo.get_all_tickets(customer_id,db)
    return tickets
