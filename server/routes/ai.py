from flask import Blueprint, current_app
from sqlalchemy.exc import SQLAlchemyError

from config import db
from models import MaintenanceRecord

from utils.auth import login_required
from utils.ownership import get_owned_asset
from utils.responses import error_response

from services.ai_service import (
    AIServiceError,
    AIConfigurationError,
    generate_maintenance_recommendations,
)


ai_bp = Blueprint("ai", __name__)


@ai_bp.post("/api/assets/<int:asset_id>/recommendations")
@login_required
def generate_recommendations(asset_id):
    asset = get_owned_asset(asset_id)

    if asset is None:
        return error_response("Asset not found.", 404)

    existing_records = asset.maintenance_records

    try:
        recommendations = generate_maintenance_recommendations(
            asset,
            existing_records,
        )

    except AIConfigurationError:
        return error_response(
            "AI recommendations are currently unavailable.",
            503,
        )

    except AIServiceError:
        current_app.logger.warning(
            "AI recommendation generation failed."
        )

        return error_response(
            "Unable to generate maintenance recommendations. "
            "Please try again later.",
            502,
        )

    if not recommendations:
        return [], 200

    records = [
        MaintenanceRecord(
            asset_id=asset.id,
            title=recommendation["title"],
            description=recommendation["description"],
            interval=recommendation["interval"],
            status="pending",
            source="ai",
        )
        for recommendation in recommendations
    ]

    try:
        db.session.add_all(records)
        db.session.commit()

    except SQLAlchemyError:
        db.session.rollback()

        current_app.logger.exception(
            "Unable to save AI recommendations."
        )

        return error_response(
            "Unable to save maintenance recommendations.",
            500,
        )

    return [record.to_dict() for record in records], 201