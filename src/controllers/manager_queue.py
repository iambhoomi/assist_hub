from src.controllers.errors import HANDLED, to_http
from src.service import manager_queue as manager_queue_service


def get_manager_queue(db):
    try:
        return manager_queue_service.get_manager_queue(db)
    except HANDLED as e:
        raise to_http(e)