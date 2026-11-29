from src.controllers.errors import HANDLED, to_http
from src.service import analytics as analytics_service


def get_summary(user, db):
    try:
        return analytics_service.get_summary(user, db)
    except HANDLED as e:
        raise to_http(e)