from datetime import date

import pytest

from config import db
from models import MaintenanceRecord


MAINTENANCE_URL = "/api/maintenance"


def asset_maintenance_url(asset):
    return f"/api/assets/{asset.id}/maintenance"


def test_create_maintenance(authenticated_client, asset):
    response = authenticated_client.post(
        asset_maintenance_url(asset),
        json={
            "title": "Rotate tires",
            "description": "Rotate all four tires.",
            "interval": "Every 5,000 miles",
            "due_date": "2027-01-15",
            "cost": "50.00",
        },
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["title"] == "Rotate tires"
    assert data["status"] == "scheduled"
    assert data["source"] == "manual"
    assert data["cost"] == 50.00
    assert data["due_date"] == "2027-01-15"
    assert data["asset_id"] == asset.id

    record = db.session.get(MaintenanceRecord, data["id"])

    assert record is not None


def test_create_completed_maintenance(
    authenticated_client, asset
):
    response = authenticated_client.post(
        asset_maintenance_url(asset),
        json={
            "title": "Oil change",
            "status": "completed",
        },
    )

    assert response.status_code == 201
    assert response.get_json()["completed_date"] == (
        date.today().isoformat()
    )


def test_create_maintenance_cannot_override_fields(
    authenticated_client, asset, other_asset
):
    response = authenticated_client.post(
        asset_maintenance_url(asset),
        json={
            "title": "Oil change",
            "asset_id": other_asset.id,
            "source": "ai",
        },
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["asset_id"] == asset.id
    assert data["source"] == "manual"


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"title": ""},
        {"title": 123},
        {"title": "a" * 121},
        {"title": "Oil change", "cost": -10},
        {"title": "Oil change", "due_date": "invalid"},
        {"title": "Oil change", "status": "invalid"},
        {"title": "Oil change", "status": "pending"},
        {
            "title": "Oil change",
            "completed_date": "2026-12-01",
            "status": "scheduled",
        },
    ],
)
def test_create_maintenance_invalid_input(
    authenticated_client, asset, payload
):
    response = authenticated_client.post(
        asset_maintenance_url(asset),
        json=payload,
    )

    assert response.status_code == 400
    assert "error" in response.get_json()


def test_get_all_maintenance(
    authenticated_client,
    maintenance_record,
    other_maintenance_record,
):
    response = authenticated_client.get(MAINTENANCE_URL)

    assert response.status_code == 200

    data = response.get_json()

    assert len(data) == 1
    assert data[0]["id"] == maintenance_record.id


def test_get_maintenance_empty(authenticated_client):
    response = authenticated_client.get(MAINTENANCE_URL)

    assert response.status_code == 200
    assert response.get_json() == []


def test_get_asset_maintenance(
    authenticated_client, asset, maintenance_record
):
    response = authenticated_client.get(
        asset_maintenance_url(asset)
    )

    assert response.status_code == 200
    assert response.get_json() == [
        maintenance_record.to_dict()
    ]


def test_get_maintenance_record(
    authenticated_client, maintenance_record
):
    response = authenticated_client.get(
        f"{MAINTENANCE_URL}/{maintenance_record.id}"
    )

    assert response.status_code == 200
    assert response.get_json() == maintenance_record.to_dict()


def test_get_other_users_maintenance(
    authenticated_client, other_maintenance_record
):
    response = authenticated_client.get(
        f"{MAINTENANCE_URL}/{other_maintenance_record.id}"
    )

    assert response.status_code == 404


def test_get_nonexistent_maintenance(authenticated_client):
    response = authenticated_client.get(
        f"{MAINTENANCE_URL}/999999"
    )

    assert response.status_code == 404


@pytest.mark.parametrize("method", ["GET", "POST"])
def test_cannot_access_other_asset_maintenance(
    authenticated_client, other_asset, method
):
    response = authenticated_client.open(
        asset_maintenance_url(other_asset),
        method=method,
        json={"title": "Unauthorized maintenance"},
    )

    assert response.status_code == 404


@pytest.mark.parametrize("method", ["GET", "POST"])
def test_nonexistent_asset_maintenance(
    authenticated_client, method
):
    response = authenticated_client.open(
        "/api/assets/999999/maintenance",
        method=method,
        json={"title": "Oil change"},
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "method, path",
    [
        ("GET", MAINTENANCE_URL),
        ("GET", f"{MAINTENANCE_URL}/1"),
        ("GET", "/api/assets/1/maintenance"),
        ("POST", "/api/assets/1/maintenance"),
    ],
)
def test_maintenance_requires_authentication(
    client, method, path
):
    response = client.open(path, method=method)

    assert response.status_code == 401