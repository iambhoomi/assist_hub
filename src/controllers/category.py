from src.controllers.errors import HANDLED, to_http
from src.service import category as category_service


def list_categories(db):
    try:
        return category_service.list_categories(db)
    except HANDLED as e:
        raise to_http(e)


def create_category(name, db):
    try:
        return category_service.create_category(name, db)
    except HANDLED as e:
        raise to_http(e)


def remove_category(category_id, db):
    try:
        return category_service.remove_category(category_id, db)
    except HANDLED as e:
        raise to_http(e)