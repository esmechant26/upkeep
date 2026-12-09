import pytest

from app import create_app
from config import db
from models import User, Asset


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
def authenticated_client(client, user):
    with client.session_transaction() as session:
        session["user_id"] = user.id

    return client