import json
from src.service import ticket_history as ticket_history_service
def tool_execute(tool_call,db):
    tool_name = tool_call.function.name
    arguments = json.loads(tool_call.function.arguments)
    if tool_name == "get_customer_history":
        return ticket_history_service.get_customer_history(customer_id=arguments["customer_id"],
                                                           db = db)