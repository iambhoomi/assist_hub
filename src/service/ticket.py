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
from src.exceptions.user import InvalidUser
from src.service import user as user_service
from src.exceptions.ticket import TicketNotFound
from src.exceptions.exceptions import RepositoryError,ServiceError
from src.exceptions.user import UserNotFound

def raise_ticket(ticket_data : TicketRaise,db):
    try:
        ticket= ticket_repo.raise_ticket(ticket_data,db)
        if not ticket:
            raise TicketNotFound()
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
    except RepositoryError as e:
        raise ServiceError(f"Can't raise a ticket as {str(e)}")

def assign_agent(agent_id,ticket_id,db):
    try:
        ticket = ticket_repo.assign_agent(agent_id,ticket_id,db)
        if not ticket:
            raise TicketNotFound()
        manager_queue_service.add_agent(ticket_id,agent_id,db)
        status = StatusEnum.ASSIGNED
        agent_queue_service.add_to_queue(agent_id,ticket_id,status,db)
        user = user_service.get_user_by_id(agent_id,db)
        if not user:
            raise UserNotFound()
        action_performed=f"Agent  {user.name} is assigned"
        ticket_history_service.add_ticket_history(agent_id,ticket.id,status,action_performed,db)

        mail_content =f"""Agent assigned successfully for 
                            agent id : {agent_id} 
                            ticket :  {ticket_id}"""
        mail_response = mail_service.send_mail(mail_content)

        return {
            "ticket_id":ticket.id,
            "mail_response":mail_response
        }
    except RepositoryError as e:
        raise ServiceError(f"Can't assigne an agent as {str(e)}")

def get_ticket_by_id(ticket_id,db):
    try:
        ticket = ticket_repo.get_ticket_by_id(ticket_id,db)
        if not ticket:
            raise TicketNotFound()
        return ticket
    except RepositoryError as e:
        raise ServiceError(f"Can't get a ticket as{str(e)}")
    
def change_status(ticket_id,status,db):
    try:
        ticket = get_ticket_by_id(ticket_id,db)
        if not ticket:
            raise TicketNotFound()
        ticket_status =ticket_repo.change_status(ticket_id,status,db)
        agent_queue_service.change_status_queue(ticket_id,status,db)
        action_performed ="Ticket status changed"
        ticket_history_service.add_ticket_history(ticket.assigned_to,ticket_id,status,action_performed,db)
        return ticket_status
    except RepositoryError as e:
        raise ServiceError(f"Can't change status as{str(e)}")
    
def escalate(ticket_id,priority,db):
    try:
        ticket = ticket_repo.escalate(ticket_id,priority,db)
        if not ticket:
            raise TicketNotFound()
        agent_id= ticket.assigned_to
        manager_queue_service.add_agent(ticket_id,agent_id,db)
        if priority==PriorityEnum.HIGH:
            manager_queue_service.escalate(ticket_id,db)
        return ticket
    except RepositoryError as e:
        raise ServiceError(f"Can't escalate as {str(e)}")

def get_all_tickets(customer_id:int,db):
    try:
        role = user_service.get_role_by_id(customer_id,db)
        if role != RoleEnum.CUSTOMER:
            raise InvalidUser()
        tickets = ticket_repo.get_all_tickets(customer_id,db)
        if not tickets :
            raise TicketNotFound()
        return tickets
    except RepositoryError as e:
        raise ServiceError(f"Can't get all tickets as {str(e)}")