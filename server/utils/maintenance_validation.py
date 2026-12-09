from utils.validation import (
    parse_string,
    parse_date,
    parse_money,
    validate_fields
)


VALID_STATUSES = ("pending", "scheduled", "completed")


def parse_status(value):
    if value not in VALID_STATUSES:
        raise ValueError("Invalid maintenance status.")

    return value


MAINTENANCE_FIELDS = {
    "title": lambda value: parse_string(
        value, "Title", required=True, max_length=120
    ),
    "description": lambda value: parse_string(
        value, "Description"
    ),
    "interval": lambda value: parse_string(
        value, "Interval", max_length=120
    ),
    "due_date": lambda value: parse_date(
        value, "Due date"
    ),
    "completed_date": lambda value: parse_date(
        value, "Completion date"
    ),
    "cost": lambda value: parse_money(
        value, "Cost"
    ),
    "status": parse_status,
}


def validate_maintenance(data, partial=False):
    return validate_fields(
        data,
        MAINTENANCE_FIELDS,
        required=("title",),
        partial=partial,
    )