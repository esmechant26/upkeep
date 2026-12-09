import re

from flask import request


def get_json_body():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {}

    return data


def normalize_username(username):
    if not isinstance(username, str):
        return ""

    return username.strip().lower()


def validate_username(username):
    if not 3 <= len(username) <= 80:
        return "Username must be between 3 and 80 characters."

    if not re.fullmatch(r"[a-z0-9_]+", username):
        return "Username may only contain letters, numbers and underscores."

    return None


def validate_password(password):
    if not isinstance(password, str):
        return "Password is required."

    if len(password) < 8:
        return "Password must be at least 8 characters."

    if len(password.encode("utf-8")) > 72:
        return "Password exceeds the maximum supported length."

    return None