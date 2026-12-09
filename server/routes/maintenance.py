from datetime import date

from flask import Blueprint

from config import db
from models import MaintenanceRecord
from utils.auth import login_required
from utils.maintenance_validation import validate_maintenance
from utils.ownership import (
    get_owned_asset,
    get_owned_maintenance,
    owned_maintenance_query,
)
from utils.responses import error_response
from utils.validation import get_json_body


maintenance_bp = Blueprint(
    "maintenance",
    __name__,
    url_prefix="/api",
)


def serialize_records(query):
    records = db.session.scalars(
        query.order_by(
            MaintenanceRecord.created_at.desc(),
            MaintenanceRecord.id.desc(),
        )
    ).all()

    return [record.to_dict() for record in records]


@maintenance_bp.get("/maintenance")
@login_required
def get_maintenance_records():
    return serialize_records(owned_maintenance_query()), 200


@maintenance_bp.get("/assets/<int:asset_id>/maintenance")
@login_required
def get_asset_maintenance(asset_id):
    asset = get_owned_asset(asset_id)

    if asset is None:
        return error_response("Asset not found.", 404)

    query = owned_maintenance_query().where(
        MaintenanceRecord.asset_id == asset.id
    )

    return serialize_records(query), 200


@maintenance_bp.post("/assets/<int:asset_id>/maintenance")
@login_required
def create_maintenance(asset_id):
    asset = get_owned_asset(asset_id)

    if asset is None:
        return error_response("Asset not found.", 404)

    try:
        fields = validate_maintenance(get_json_body())
    except ValueError as error:
        return error_response(str(error))

    status = fields.get("status", "scheduled")

    if status == "pending":
        return error_response(
            "Pending status is reserved for AI suggestions."
        )

    if status == "completed":
        fields["completed_date"] = (
            fields.get("completed_date") or date.today()
        )
    elif fields.get("completed_date") is not None:
        return error_response(
            "Only completed records can have a completion date."
        )

    record = MaintenanceRecord(
        **fields,
        asset_id=asset.id,
        source="manual",
    )

    db.session.add(record)
    db.session.commit()

    return record.to_dict(), 201


@maintenance_bp.get("/maintenance/<int:record_id>")
@login_required
def get_maintenance_record(record_id):
    record = get_owned_maintenance(record_id)

    if record is None:
        return error_response("Maintenance record not found.", 404)

    return record.to_dict(), 200