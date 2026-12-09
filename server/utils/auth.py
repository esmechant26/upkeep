from flask import session

from config import db
from models import User


def start_session(user):
    session.clear()
    session["user_id"] = user.id


def get_current_user():
    user_id = session.get("user_id")

    if user_id is None:
        return None

    user = db.session.get(User, user_id)

    if user is None:
        session.clear()

    return user