from flask import g

from config import db
from models import Asset


def get_owned_asset(asset_id):
    return db.session.scalar(
        db.select(Asset).where(
            Asset.id == asset_id,
            Asset.user_id == g.current_user.id,
        )
    )