from flask import Blueprint, g

from config import db
from models import Asset
from utils.auth import login_required
from utils.asset_validation import validate_asset
from utils.ownership import get_owned_asset
from utils.responses import error_response
from utils.validation import get_json_body


assets_bp = Blueprint("assets", __name__, url_prefix="/api/assets")


@assets_bp.get("")
@login_required
def get_assets():
    assets = db.session.scalars(
        db.select(Asset)
        .where(Asset.user_id == g.current_user.id)
        .order_by(Asset.created_at.desc(), Asset.id.desc())
    ).all()

    return [asset.to_dict() for asset in assets], 200


@assets_bp.post("")
@login_required
def create_asset():
    data = get_json_body()

    try:
        fields = validate_asset(data)
    except ValueError as error:
        return error_response(str(error))

    asset = Asset(
        **fields,
        user_id=g.current_user.id,
    )

    db.session.add(asset)
    db.session.commit()

    return asset.to_dict(), 201


@assets_bp.get("/<int:asset_id>")
@login_required
def get_asset(asset_id):
    asset = get_owned_asset(asset_id)

    if asset is None:
        return error_response("Asset not found.", 404)

    return asset.to_dict(), 200

@assets_bp.patch("/<int:asset_id>")
@login_required
def update_asset(asset_id):
    asset = get_owned_asset(asset_id)

    if asset is None:
        return error_response("Asset not found.", 404)

    data = get_json_body()

    try:
        fields = validate_asset(data, partial=True)
    except ValueError as error:
        return error_response(str(error))

    if not fields:
        return error_response("No valid fields provided.")

    for field, value in fields.items():
        setattr(asset, field, value)

    db.session.commit()

    return asset.to_dict(), 200


@assets_bp.delete("/<int:asset_id>")
@login_required
def delete_asset(asset_id):
    asset = get_owned_asset(asset_id)

    if asset is None:
        return error_response("Asset not found.", 404)

    db.session.delete(asset)
    db.session.commit()

    return "", 204