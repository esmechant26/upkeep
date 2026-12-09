from functools import wraps

from flask import g, session

from config import db
from models import User
from utils.responses import error_response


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


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        user = get_current_user()

        if user is None:
            return error_response("Authentication required.", 401)

        g.current_user = user

        return view(*args, **kwargs)

    return wrapped_view