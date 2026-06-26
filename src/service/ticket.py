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
from src.schemas.ticket import PriorityChange
from datetime import datetime
from src.exceptions.ticket import NotAllowed

def raise_ticket(ticket_data : TicketRaise,customer_id,db):
    try:
        ticket= ticket_repo.raise_ticket(ticket_data,customer_id,db)
        if not ticket:
            raise TicketNotFound()
        manager_queue_service.add_to_queue(ticket.id,customer_id,db)
        data = {
            "ticket_id" : ticket.id,
            "agent_id":None,
            "customer_id": customer_id,
            "action_performed": "Ticket raised by customer",
            "previous_status":None,
            "current_status": StatusEnum.ASSIGNED,
            "created_at": datetime.now(),
            "updated_at":datetime.now(),
            "resolved_at": None
        }
    
        ticket_history_service.create_ticket_history(data,db)
        mail_content =f"""Ticket raised successfully for 
                            customer id : {customer_id} 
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
        history =ticket_history_service.get_ticket_history_by_id(ticket_id,db)
        data = {
            "ticket_id" : ticket.id,
            "agent_id":agent_id,
            "customer_id": ticket.customer_id,
            "action_performed": f"Agent  {user.name} is assigned",
            "previous_status":history.current_status,
            "current_status": StatusEnum.ASSIGNED,
            "created_at": history.created_at,
            "updated_at":datetime.now(),
            "resolved_at": None
        }

        ticket_history_service.create_ticket_history(data,db)

        mail_content =f"""Agent assigned successfully for 
                            agent id : {agent_id} 
                            ticket :  {ticket_id}"""
        mail_response = mail_service.send_mail(mail_content)

        return {
            "ticket_id":ticket.id,
            "mail_response":mail_response
        }
    except RepositoryError as e:
        raise ServiceError(f"Can't assign an agent as {str(e)}")

def re_assign_agent(agent_id,ticket_id,db):
    try:
        ticket = ticket_repo.re_assign_agent(agent_id,ticket_id,db)
        if not ticket:
            raise TicketNotFound()
        manager_queue_service.add_agent(ticket_id,agent_id,db)
        status = StatusEnum.RE_ASSIGNED
        prev_agent_id = ticket.assigned_to
        agent_queue_service.remove_from_queue(ticket_id,prev_agent_id,db)
        agent_queue_service.add_to_queue(agent_id,ticket_id,status,db)
        user = user_service.get_user_by_id(agent_id,db)
        if not user:
            raise UserNotFound()
    
        history =ticket_history_service.get_ticket_history_by_id(ticket_id,db)
        data = {
            "ticket_id" : ticket.id,
            "agent_id":agent_id,
            "customer_id": ticket.customer_id,
            "action_performed": f"Agent  {user.name} is re_assigned",
            "previous_status":history.current_status,
            "current_status": StatusEnum.RE_ASSIGNED,
            "created_at": history.created_at,
            "updated_at":datetime.now(),
            "resolved_at": None
        }

        ticket_history_service.create_ticket_history(data,db)

        mail_content =f"""Agent re_assigned successfully for 
                            agent id : {agent_id} 
                            ticket :  {ticket_id}"""
        mail_response = mail_service.send_mail(mail_content)

        return {
            "ticket_id":ticket.id,
            "mail_response":mail_response
        }
    except RepositoryError as e:
        raise ServiceError(f"Can't assign an agent as {str(e)}")


def get_ticket_by_id(ticket_id,db):
    try:
        ticket = ticket_repo.get_ticket_by_id(ticket_id,db)
        if not ticket:
            raise TicketNotFound()
        return ticket
    except RepositoryError as e:
        raise ServiceError(f"Can't get a ticket as{str(e)}")
    
def change_status(ticket_id,status,agent_id,db):
    try:
        ticket = get_ticket_by_id(ticket_id,db)
        if not ticket:
            raise TicketNotFound()
        if ticket.assigned_to != agent_id:
            raise NotAllowed()
        ticket_status =ticket_repo.change_status(ticket_id,status,db)
        agent_queue_service.change_status_queue(ticket_id,status,db)
        if status == StatusEnum.RESOLVED:
            action_performed="Ticket is resolved"
            resolved_at = datetime.now()
        else:
            action_performed ="Ticket status changed"
            resolved_at = None
        history =ticket_history_service.get_ticket_history_by_id(ticket_id,db)
        data = {
            "ticket_id" : ticket.id,
            "agent_id":ticket.assigned_to,
            "customer_id": ticket.customer_id,
            "action_performed": action_performed,
            "previous_status":history.current_status,
            "current_status": status,
            "created_at": history.created_at,
            "updated_at":datetime.now(),
            "resolved_at": resolved_at
        }

        ticket_history_service.create_ticket_history(data,db)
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
        history =ticket_history_service.get_ticket_history_by_id(ticket_id,db)

        data = {
            "ticket_id" : ticket.id,
            "agent_id":ticket.assigned_to,
            "customer_id": ticket.customer_id,
            "action_performed": f"Ticket priority changed to {priority}",
            "previous_status":history.current_status,
            "current_status": ticket.status,
            "created_at": history.created_at,
            "updated_at":datetime.now(),
            "resolved_at": None
        }

        ticket_history_service.create_ticket_history(data,db)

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
    
def change_priority(ticket_id:int,agent_id,data:PriorityChange,db):
    try:
        ticket = get_ticket_by_id(ticket_id,db)
        if not ticket:
            raise TicketNotFound()
        if ticket.assigned_to != agent_id:
            raise InvalidUser()
        ticket = ticket_repo.change_priority(ticket_id,data,db)
        print(ticket)
        print(ticket.status)
        history =ticket_history_service.get_ticket_history_by_id(ticket_id,db)

        data = {
            "ticket_id" : ticket.id,
            "agent_id":ticket.assigned_to,
            "customer_id": ticket.customer_id,
            "action_performed": f"Ticket priority changed to {data.priority}",
            "previous_status":history.current_status,
            "current_status": ticket.status,
            "created_at": history.created_at,
            "updated_at":datetime.now(),
            "resolved_at": None
        }

        ticket_history_service.create_ticket_history(data,db)

        return ticket
    
    except RepositoryError as e:
        raise ServiceError(f"Can't change priority as {str(e)}")