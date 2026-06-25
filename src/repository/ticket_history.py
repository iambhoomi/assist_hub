from src.models.ticket_history import TicketHistory

def create_ticket_history(data,db):
    history = TicketHistory(
        ticket_id=data["ticket_id"],
        customer_id= data["customer_id"],
        action_performed=data["action_performed"],
        current_status=data["current_status"],
        created_at=data["created_at"],
        updated_at=data["updated_at"]
    )
    db.add(history)
    db.commit()
    db.refresh(history)
    return history

def get_ticket_history(ticket_id,db):
    history = db.query(TicketHistory).filter(TicketHistory.ticket_id==ticket_id).first()
    return history

#######
def add_ticket_history(data,db):
    history = get_ticket_history(data.ticket_id,db)

def get_customer_history(customer_id:int,db):
    tickets = db.query(TicketHistory).filter(TicketHistory.customer_id==customer_id).all()
    return tickets

    