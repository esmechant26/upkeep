from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from config import db
from models import User, Asset, MaintenanceRecord


def test_password_hashing(user):
    assert user.password_hash != "TestPassword123!"
    assert user.check_password("TestPassword123!")
    assert not user.check_password("incorrect-password")


def test_user_serialization(user):
    assert user.to_dict() == {
        "id": user.id,
        "username": "testuser",
    }


def test_unique_username(user):
    duplicate = User(username=user.username)
    duplicate.set_password("AnotherPassword123!")

    db.session.add(duplicate)

    with pytest.raises(IntegrityError):
        db.session.commit()

    db.session.rollback()


def test_asset_ownership(user, asset):
    assert asset.user_id == user.id
    assert asset.user == user
    assert asset in user.assets


def test_asset_serialization(asset):
    asset.purchase_date = date(2026, 10, 1)
    asset.purchase_price = Decimal("34500.00")

    db.session.commit()

    data = asset.to_dict()

    assert data["name"] == "Ford Maverick"
    assert data["year"] == 2026
    assert data["purchase_date"] == "2026-10-01"
    assert data["purchase_price"] == 34500.00
    assert data["user_id"] == asset.user_id


def test_maintenance_relationship(asset):
    record = MaintenanceRecord(
        title="Oil change",
        asset_id=asset.id,
    )

    db.session.add(record)
    db.session.commit()

    assert record.asset == asset
    assert record in asset.maintenance_records
    assert record.status == "scheduled"
    assert record.source == "manual"


def test_ai_maintenance_suggestion(asset):
    record = MaintenanceRecord(
        title="Rotate tires",
        description="Rotate tires to promote even wear.",
        interval="Every 5,000 miles",
        status="pending",
        source="ai",
        asset_id=asset.id,
    )

    db.session.add(record)
    db.session.commit()

    data = record.to_dict()

    assert data["status"] == "pending"
    assert data["source"] == "ai"
    assert data["asset_id"] == asset.id


@pytest.mark.parametrize(
    "invalid_fields",
    [
        {"status": "invalid"},
        {"source": "invalid"},
        {"cost": Decimal("-10.00")},
    ],
)
def test_maintenance_constraints(asset, invalid_fields):
    record = MaintenanceRecord(
        title="Test maintenance",
        asset_id=asset.id,
        **invalid_fields,
    )

    db.session.add(record)

    with pytest.raises(IntegrityError):
        db.session.commit()

    db.session.rollback()


def test_cascade_delete(user, asset):
    record = MaintenanceRecord(
        title="Oil change",
        asset_id=asset.id,
    )

    db.session.add(record)
    db.session.commit()

    user_id = user.id
    asset_id = asset.id
    record_id = record.id

    db.session.delete(user)
    db.session.commit()

    assert db.session.get(User, user_id) is None
    assert db.session.get(Asset, asset_id) is None
    assert db.session.get(MaintenanceRecord, record_id) is None