from src.controllers.errors import HANDLED, to_http
from src.service import user as user_service


def customer_signup(data, db):
    try:
        return user_service.customer_signup(data, db)
    except HANDLED as e:
        raise to_http(e)


def create_agent(data, db):
    try:
        return user_service.create_agent(data, db)
    except HANDLED as e:
        raise to_http(e)


def get_all_agents(db):
    try:
        return user_service.get_all_agents(db)
    except HANDLED as e:
        raise to_http(e)


def get_user_by_id(user_id, db):
    try:
        return user_service.get_user_or_404(user_id, db)  # raises UserNotFound, which becomes a 404
    except HANDLED as e:
        raise to_http(e)


def get_me(user, db):
    try:
        return user_service.get_me(user, db)
    except HANDLED as e:
        raise to_http(e)


def change_password(user, data, db):
    try:
        return user_service.change_password(user, data, db)
    except HANDLED as e:
        raise to_http(e)


def update_profile(user, data, db):
    try:
        return user_service.update_profile(user, data, db)
    except HANDLED as e:
        raise to_http(e)