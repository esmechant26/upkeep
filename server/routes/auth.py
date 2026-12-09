from flask import Blueprint, session
from sqlalchemy.exc import IntegrityError

from config import db
from models import User
from utils.auth import start_session, get_current_user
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

    start_session(user)

    return user.to_dict(), 201


@auth_bp.post("/login")
def login():
    data = get_json_body()

    username = normalize_username(data.get("username"))
    password = data.get("password")

    if validate_username(username) or validate_password(password):
        return error_response("Invalid username or password.", 401)

    user = db.session.scalar(
        db.select(User).where(User.username == username)
    )

    if user is None or not user.check_password(password):
        return error_response("Invalid username or password.", 401)

    start_session(user)

    return user.to_dict(), 200


@auth_bp.post("/logout")
def logout():
    session.clear()

    return {"message": "Logged out successfully."}, 200


@auth_bp.get("/me")
def me():
    user = get_current_user()

    if user is None:
        return error_response("Authentication required.", 401)

    return user.to_dict(), 200