import pytest

from config import db
from models import User


REGISTER_URL = "/api/auth/register"


def test_register_success(client):
    response = client.post(
        REGISTER_URL,
        json={
            "username": "newuser",
            "password": "Password123!",
        },
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["username"] == "newuser"
    assert "password" not in data
    assert "password_hash" not in data

    user = db.session.get(User, data["id"])

    assert user is not None
    assert user.check_password("Password123!")

    with client.session_transaction() as session:
        assert session["user_id"] == user.id


def test_register_normalizes_username(client):
    response = client.post(
        REGISTER_URL,
        json={
            "username": "  NewUser  ",
            "password": "Password123!",
        },
    )

    assert response.status_code == 201
    assert response.get_json()["username"] == "newuser"


def test_register_duplicate_username(client, user):
    response = client.post(
        REGISTER_URL,
        json={
            "username": user.username,
            "password": "Password123!",
        },
    )

    assert response.status_code == 409
    assert "error" in response.get_json()


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"username": "ab", "password": "Password123!"},
        {"username": "invalid name", "password": "Password123!"},
        {"username": "newuser", "password": "short"},
        {"username": "newuser"},
        {"password": "Password123!"},
        {"username": 123, "password": "Password123!"},
        {"username": "newuser", "password": 123},
        {"username": "newuser", "password": "a" * 73},
    ],
)
def test_register_invalid_input(client, payload):
    response = client.post(REGISTER_URL, json=payload)

    assert response.status_code == 400
    assert "error" in response.get_json()


def test_register_invalid_json(client):
    response = client.post(
        REGISTER_URL,
        data="{invalid",
        content_type="application/json",
    )

    assert response.status_code == 400
    assert "error" in response.get_json()