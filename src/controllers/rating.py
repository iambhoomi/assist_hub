from src.controllers.errors import HANDLED, to_http
from src.service import rating as rating_service
from src.service import connection as live


def add_rating(ticket_id, rating_data, customer, db):
    try:
        rating = rating_service.add_rating(ticket_id, rating_data, customer, db)
    except HANDLED as e:
        raise to_http(e)
    live.push({"type": "rating_added", "ticket_id": ticket_id, "stars": rating.stars}, managers=True)
    return rating


def get_all_ratings(db):
    try:
        return rating_service.get_all_ratings(db)
    except HANDLED as e:
        raise to_http(e)