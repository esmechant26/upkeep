import pytest

from app import create_app
from config import db
from models import User, Asset, MaintenanceRecord


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret-key",
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def user(app):
    user = User(username="testuser")
    user.set_password("TestPassword123!")

    db.session.add(user)
    db.session.commit()

    return user


@pytest.fixture
def asset(user):
    asset = Asset(
        name="Ford Maverick",
        category="Vehicle",
        make="Ford",
        model="Maverick",
        year=2026,
        user_id=user.id,
    )

    db.session.add(asset)
    db.session.commit()

    return asset

@pytest.fixture
def other_asset(app):
    other_user = User(username="otheruser")
    other_user.set_password("Password123!")

    asset = Asset(
        name="Other user's tractor",
        category="Equipment",
        user=other_user,
    )

    db.session.add(other_user)
    db.session.commit()

    return asset

@pytest.fixture
def authenticated_client(client, user):
    with client.session_transaction() as session:
        session["user_id"] = user.id

    return client

@pytest.fixture
def maintenance_record(asset):
    record = MaintenanceRecord(
        title="Oil change",
        description="Replace engine oil and filter.",
        interval="Every 5,000 miles",
        asset_id=asset.id,
    )

    db.session.add(record)
    db.session.commit()

    return record


@pytest.fixture
def other_maintenance_record(other_asset):
    record = MaintenanceRecord(
        title="Replace air filter",
        asset_id=other_asset.id,
    )

    db.session.add(record)
    db.session.commit()

    return record

@pytest.fixture
def ai_suggestion(asset):
    record = MaintenanceRecord(
        title="Inspect brake pads",
        description="Check brake pads for excessive wear.",
        interval="Every 10,000 miles",
        status="pending",
        source="ai",
        asset_id=asset.id,
    )

    db.session.add(record)
    db.session.commit()

    return record