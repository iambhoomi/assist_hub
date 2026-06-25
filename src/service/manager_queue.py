from src.repository import manager_queue as manager_queue_repo

def add_to_queue(ticket_id,customer_id,db):
    return manager_queue_repo.add_to_queue(ticket_id,customer_id,db)

def escalate(ticket_id,db):
    return manager_queue_repo.escalate(ticket_id,db)
# def remove_from_queue(ticket_id,db):
#     return manager_queue_repo.remove_from_queue(ticket_id,db)

def add_agent(ticket_id,agent_id,db):
    return manager_queue_repo.add_agent(ticket_id,agent_id,db)