from src.schemas.ticket import TicketRaise
from src.repository import ticket as ticket_repo
from src.service import manager_queue as manager_queue_service
from src.service import mail as mail_service
from src.service import agent_queue as agent_queue_service


def raise_ticket(ticket_data : TicketRaise,db):
    ticket= ticket_repo.raise_ticket(ticket_data,db)
    manager_queue_service.add_to_queue(ticket.id,ticket.customer_id,db)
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
    agent_queue_service.add_to_queue(agent_id,ticket_id,db)
    
    mail_content =f"""Agent assigned successfully for 
                        agent id : {agent_id} 
                        ticket :  {ticket_id}"""
    mail_response = mail_service.send_mail(mail_content)

    return {
        "ticket_id":ticket.id,
        "mail_response":mail_response
    }
