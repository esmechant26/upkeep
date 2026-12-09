from flask import g

from config import db
from models import Asset, MaintenanceRecord


def get_owned_asset(asset_id):
    return db.session.scalar(
        db.select(Asset).where(
            Asset.id == asset_id,
            Asset.user_id == g.current_user.id,
        )
    )

def owned_maintenance_query():
    return (
        db.select(MaintenanceRecord)
        .join(Asset)
        .where(Asset.user_id == g.current_user.id)
    )


def get_owned_maintenance(record_id):
    return db.session.scalar(
        owned_maintenance_query().where(
            MaintenanceRecord.id == record_id
        )
    )