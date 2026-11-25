from src.controllers.errors import HANDLED, to_http
from src.service import notification as notification_service


def get_notifications(user_id, db):
    try:
        return notification_service.get_notifications(user_id, db)
    except HANDLED as e:
        raise to_http(e)


def mark_all_read(user_id, db):
    try:
        return notification_service.mark_all_read(user_id, db)
    except HANDLED as e:
        raise to_http(e)