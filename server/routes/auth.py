from flask import Blueprint, session
from sqlalchemy.exc import IntegrityError

from config import db
from models import User
from utils.responses import error_response
from utils.validation import (
    get_json_body,
    normalize_username,
    validate_username,
    validate_password,
)


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    data = get_json_body()

    username = normalize_username(data.get("username"))
    password = data.get("password")

    error = validate_username(username) or validate_password(password)

    if error:
        return error_response(error)

    user = User(username=username)
    user.set_password(password)

    db.session.add(user)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return error_response("Username already exists.", 409)

    session.clear()
    session["user_id"] = user.id

    return user.to_dict(), 201