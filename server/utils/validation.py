import re
from flask import request
from datetime import date
from decimal import Decimal, InvalidOperation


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

def parse_string(value, field, required=False, max_length=None):
    if value is None:
        if required:
            raise ValueError(f"{field} is required.")
        return None

    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string.")

    value = value.strip()

    if not value:
        if required:
            raise ValueError(f"{field} is required.")
        return None

    if max_length is not None and len(value) > max_length:
        raise ValueError(
            f"{field} must not exceed {max_length} characters."
        )

    return value


def parse_integer(value, field, minimum=None, maximum=None):
    if value is None or value == "":
        return None

    if isinstance(value, bool):
        raise ValueError(f"{field} must be an integer.")

    if not isinstance(value, (int, str)):
        raise ValueError(f"{field} must be an integer.")

    try:
        value = int(value)
    except (ValueError, TypeError):
        raise ValueError(f"{field} must be an integer.")

    if minimum is not None and value < minimum:
        raise ValueError(f"{field} must be at least {minimum}.")

    if maximum is not None and value > maximum:
        raise ValueError(f"{field} must not exceed {maximum}.")

    return value


def parse_date(value, field):
    if value is None or value == "":
        return None

    if not isinstance(value, str):
        raise ValueError(f"{field} must use YYYY-MM-DD format.")

    try:
        parsed = date.fromisoformat(value)

        if parsed.isoformat() != value:
            raise ValueError

        return parsed
    except ValueError:
        raise ValueError(f"{field} must use YYYY-MM-DD format.")


def parse_money(value, field):
    if value is None or value == "":
        return None

    try:
        amount = Decimal(str(value))

        if not amount.is_finite():
            raise ValueError

        if amount < 0 or amount > Decimal("99999999.99"):
            raise ValueError

        return amount.quantize(Decimal("0.01"))

    except (InvalidOperation, ValueError):
        raise ValueError(f"{field} must be a valid nonnegative amount.")

def validate_fields(data, parsers, required=(), partial=False):
    validated = {}

    for field, parser in parsers.items():
        if field in data:
            validated[field] = parser(data[field])
        elif not partial and field in required:
            validated[field] = parser(None)

    return validated