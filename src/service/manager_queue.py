from src.repository import manager_queue as manager_queue_repo

def add_to_queue(ticket_id,customer_id,db):
    return manager_queue_repo.add_to_queue(ticket_id,customer_id,db)

