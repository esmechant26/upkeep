import pytest

from config import db
from models import User, Asset


ASSETS_URL = "/api/assets"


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


def test_create_asset(authenticated_client, user):
    response = authenticated_client.post(
        ASSETS_URL,
        json={
            "name": "Ford Maverick",
            "category": "Vehicle",
            "make": "Ford",
            "model": "Maverick",
            "year": 2026,
            "purchase_date": "2026-10-01",
            "purchase_price": "34500.00",
            "notes": "Hybrid AWD",
        },
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["name"] == "Ford Maverick"
    assert data["year"] == 2026
    assert data["purchase_price"] == 34500.00
    assert data["user_id"] == user.id

    asset = db.session.get(Asset, data["id"])

    assert asset is not None
    assert asset.user_id == user.id


def test_create_asset_required_fields(authenticated_client):
    response = authenticated_client.post(
        ASSETS_URL,
        json={
            "name": "Chainsaw",
            "category": "Tool",
        },
    )

    assert response.status_code == 201
    assert response.get_json()["make"] is None


def test_create_asset_cannot_override_owner(
    authenticated_client, user, other_asset
):
    response = authenticated_client.post(
        ASSETS_URL,
        json={
            "name": "Chainsaw",
            "category": "Tool",
            "user_id": other_asset.user_id,
        },
    )

    assert response.status_code == 201
    assert response.get_json()["user_id"] == user.id


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"name": "Chainsaw"},
        {"category": "Tool"},
        {"name": " ", "category": "Tool"},
        {"name": 123, "category": "Tool"},
        {"name": "a" * 121, "category": "Tool"},
        {"name": "Truck", "category": "Vehicle", "year": -1},
        {"name": "Truck", "category": "Vehicle", "year": 2026.5},
        {"name": "Truck", "category": "Vehicle", "year": True},
        {
            "name": "Truck",
            "category": "Vehicle",
            "purchase_price": -100,
        },
        {
            "name": "Truck",
            "category": "Vehicle",
            "purchase_price": "NaN",
        },
        {
            "name": "Truck",
            "category": "Vehicle",
            "purchase_date": "invalid",
        },
    ],
)
def test_create_asset_invalid_input(authenticated_client, payload):
    response = authenticated_client.post(
        ASSETS_URL,
        json=payload,
    )

    assert response.status_code == 400
    assert "error" in response.get_json()


def test_get_assets_empty(authenticated_client):
    response = authenticated_client.get(ASSETS_URL)

    assert response.status_code == 200
    assert response.get_json() == []


def test_get_assets_only_returns_owned_assets(
    authenticated_client, asset, other_asset
):
    response = authenticated_client.get(ASSETS_URL)

    assert response.status_code == 200

    data = response.get_json()

    assert len(data) == 1
    assert data[0]["id"] == asset.id


def test_get_asset(authenticated_client, asset):
    response = authenticated_client.get(
        f"{ASSETS_URL}/{asset.id}"
    )

    assert response.status_code == 200
    assert response.get_json() == asset.to_dict()


def test_get_nonexistent_asset(authenticated_client):
    response = authenticated_client.get(
        f"{ASSETS_URL}/999999"
    )

    assert response.status_code == 404


def test_get_other_users_asset(authenticated_client, other_asset):
    response = authenticated_client.get(
        f"{ASSETS_URL}/{other_asset.id}"
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "method, path",
    [
        ("GET", ASSETS_URL),
        ("POST", ASSETS_URL),
        ("GET", f"{ASSETS_URL}/1"),
    ],
)
def test_assets_require_authentication(client, method, path):
    response = client.open(path, method=method)

    assert response.status_code == 401

def test_update_asset(authenticated_client, asset):
    response = authenticated_client.patch(
        f"{ASSETS_URL}/{asset.id}",
        json={
            "name": "Updated Maverick",
            "notes": "Winter tires installed.",
            "purchase_price": "34000.00",
        },
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["name"] == "Updated Maverick"
    assert data["notes"] == "Winter tires installed."
    assert data["purchase_price"] == 34000.00

    db.session.refresh(asset)

    assert asset.name == "Updated Maverick"


def test_update_asset_partial(authenticated_client, asset):
    response = authenticated_client.patch(
        f"{ASSETS_URL}/{asset.id}",
        json={"notes": "Updated notes"},
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["notes"] == "Updated notes"
    assert data["name"] == "Ford Maverick"
    assert data["category"] == "Vehicle"
    assert data["year"] == 2026


def test_update_asset_clear_optional_field(
    authenticated_client, asset
):
    response = authenticated_client.patch(
        f"{ASSETS_URL}/{asset.id}",
        json={"make": None},
    )

    assert response.status_code == 200
    assert response.get_json()["make"] is None


def test_update_asset_cannot_change_owner(
    authenticated_client, asset, user, other_asset
):
    response = authenticated_client.patch(
        f"{ASSETS_URL}/{asset.id}",
        json={
            "notes": "Updated notes",
            "user_id": other_asset.user_id,
        },
    )

    assert response.status_code == 200
    assert response.get_json()["user_id"] == user.id


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"name": ""},
        {"name": None},
        {"category": None},
        {"year": -1},
        {"purchase_price": -100},
        {"purchase_date": "invalid"},
        {"id": 999999},
    ],
)
def test_update_asset_invalid_input(
    authenticated_client, asset, payload
):
    response = authenticated_client.patch(
        f"{ASSETS_URL}/{asset.id}",
        json=payload,
    )

    assert response.status_code == 400
    assert "error" in response.get_json()


def test_update_asset_validation_is_atomic(
    authenticated_client, asset
):
    response = authenticated_client.patch(
        f"{ASSETS_URL}/{asset.id}",
        json={
            "name": "Changed name",
            "year": -1,
        },
    )

    assert response.status_code == 400

    db.session.refresh(asset)

    assert asset.name == "Ford Maverick"


def test_delete_asset(authenticated_client, asset):
    asset_id = asset.id

    response = authenticated_client.delete(
        f"{ASSETS_URL}/{asset_id}"
    )

    assert response.status_code == 204
    assert response.data == b""
    assert db.session.get(Asset, asset_id) is None


@pytest.mark.parametrize("method", ["PATCH", "DELETE"])
def test_cannot_modify_other_users_asset(
    authenticated_client, other_asset, method
):
    response = authenticated_client.open(
        f"{ASSETS_URL}/{other_asset.id}",
        method=method,
        json={"name": "Unauthorized change"},
    )

    assert response.status_code == 404

    db.session.refresh(other_asset)

    assert other_asset.name == "Other user's tractor"


@pytest.mark.parametrize("method", ["PATCH", "DELETE"])
def test_modify_nonexistent_asset(
    authenticated_client, method
):
    response = authenticated_client.open(
        f"{ASSETS_URL}/999999",
        method=method,
        json={"name": "Updated asset"},
    )

    assert response.status_code == 404


@pytest.mark.parametrize("method", ["PATCH", "DELETE"])
def test_asset_modification_requires_authentication(
    client, asset, method
):
    response = client.open(
        f"{ASSETS_URL}/{asset.id}",
        method=method,
    )

    assert response.status_code == 401