from datetime import date

from utils.validation import (
    parse_string,
    parse_integer,
    parse_date,
    parse_money,
)


ASSET_FIELDS = {
    "name": lambda value: parse_string(
        value, "Name", required=True, max_length=120
    ),
    "category": lambda value: parse_string(
        value, "Category", required=True, max_length=80
    ),
    "make": lambda value: parse_string(
        value, "Make", max_length=80
    ),
    "model": lambda value: parse_string(
        value, "Model", max_length=80
    ),
    "year": lambda value: parse_integer(
        value,
        "Year",
        minimum=1,
        maximum=date.today().year + 1,
    ),
    "usage": lambda value: parse_string(value, "Usage"),
    "purchase_date": lambda value: parse_date(
        value, "Purchase date"
    ),
    "purchase_price": lambda value: parse_money(
        value, "Purchase price"
    ),
    "notes": lambda value: parse_string(value, "Notes"),
}


def validate_asset(data, partial=False):
    validated = {}

    for field, parser in ASSET_FIELDS.items():
        if field in data:
            validated[field] = parser(data[field])
        elif not partial and field in ("name", "category"):
            validated[field] = parser(None)

    return validated