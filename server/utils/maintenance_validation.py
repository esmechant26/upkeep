from utils.validation import (
    parse_string,
    parse_date,
    parse_money,
    validate_fields
)
from datetime import date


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

def validate_maintenance_state(fields, record=None):
    current_status = record.status if record else "scheduled"
    current_completed_date = record.completed_date if record else None

    status = fields.get("status", current_status)

    if status == "pending" and (
        record is None or current_status != "pending"
    ):
        raise ValueError(
            "Pending status is reserved for new AI suggestions."
        )

    completed_date = fields.get(
        "completed_date", current_completed_date
    )

    if status == "completed":
        fields["completed_date"] = completed_date or date.today()

    else:
        if fields.get("completed_date") is not None:
            raise ValueError(
                "Only completed records can have a completion date."
            )

        if current_status == "completed":
            fields["completed_date"] = None

    return fields