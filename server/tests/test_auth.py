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


LOGIN_URL = "/api/auth/login"
LOGOUT_URL = "/api/auth/logout"
ME_URL = "/api/auth/me"


def test_login_success(client, user):
    response = client.post(
        LOGIN_URL,
        json={
            "username": user.username,
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 200
    assert response.get_json() == user.to_dict()

    with client.session_transaction() as session:
        assert session["user_id"] == user.id


def test_login_normalizes_username(client, user):
    response = client.post(
        LOGIN_URL,
        json={
            "username": "  TESTUSER  ",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 200
    assert response.get_json()["id"] == user.id


@pytest.mark.parametrize(
    "payload",
    [
        {
            "username": "testuser",
            "password": "IncorrectPassword!",
        },
        {
            "username": "nonexistent",
            "password": "TestPassword123!",
        },
        {},
        {"username": "testuser"},
        {"username": "testuser", "password": 123},
        {"username": "testuser", "password": "a" * 73},
    ],
)
def test_login_invalid_credentials(client, user, payload):
    response = client.post(LOGIN_URL, json=payload)

    assert response.status_code == 401
    assert response.get_json() == {
        "error": "Invalid username or password."
    }

    with client.session_transaction() as session:
        assert "user_id" not in session


def test_current_user(authenticated_client, user):
    response = authenticated_client.get(ME_URL)

    assert response.status_code == 200
    assert response.get_json() == user.to_dict()


def test_current_user_unauthenticated(client):
    response = client.get(ME_URL)

    assert response.status_code == 401


def test_current_user_stale_session(client):
    with client.session_transaction() as session:
        session["user_id"] = 999999

    response = client.get(ME_URL)

    assert response.status_code == 401

    with client.session_transaction() as session:
        assert "user_id" not in session


def test_logout(authenticated_client):
    response = authenticated_client.post(LOGOUT_URL)

    assert response.status_code == 200

    with authenticated_client.session_transaction() as session:
        assert "user_id" not in session

    response = authenticated_client.get(ME_URL)

    assert response.status_code == 401


def test_logout_unauthenticated(client):
    response = client.post(LOGOUT_URL)

    assert response.status_code == 200

def test_authentication_lifecycle(client):
    credentials = {
        "username": "lifecycle_user",
        "password": "Password123!",
    }

    response = client.post(REGISTER_URL, json=credentials)
    assert response.status_code == 201

    registered_user = response.get_json()

    response = client.get(ME_URL)
    assert response.status_code == 200
    assert response.get_json() == registered_user

    response = client.post(LOGOUT_URL)
    assert response.status_code == 200

    response = client.get(ME_URL)
    assert response.status_code == 401

    response = client.post(LOGIN_URL, json=credentials)
    assert response.status_code == 200

    response = client.get(ME_URL)
    assert response.status_code == 200
    assert response.get_json() == registered_user