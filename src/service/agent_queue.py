from src.repository import agent_queue as agent_queue_repo

def add_to_queue(agent_id,ticket_id,status,db):
        return agent_queue_repo.add_to_queue(agent_id,ticket_id,status,db)