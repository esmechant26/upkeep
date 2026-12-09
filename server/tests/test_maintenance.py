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

def test_update_maintenance(
    authenticated_client, maintenance_record
):
    response = authenticated_client.patch(
        f"{MAINTENANCE_URL}/{maintenance_record.id}",
        json={
            "title": "Engine oil change",
            "cost": "75.00",
            "due_date": "2027-02-01",
        },
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["title"] == "Engine oil change"
    assert data["cost"] == 75.00
    assert data["due_date"] == "2027-02-01"
    assert data["interval"] == "Every 5,000 miles"

    db.session.refresh(maintenance_record)

    assert maintenance_record.title == "Engine oil change"


def test_complete_maintenance(
    authenticated_client, maintenance_record
):
    response = authenticated_client.patch(
        f"{MAINTENANCE_URL}/{maintenance_record.id}",
        json={"status": "completed"},
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "completed"
    assert data["completed_date"] == date.today().isoformat()


def test_complete_maintenance_with_custom_date(
    authenticated_client, maintenance_record
):
    response = authenticated_client.patch(
        f"{MAINTENANCE_URL}/{maintenance_record.id}",
        json={
            "status": "completed",
            "completed_date": "2026-12-01",
        },
    )

    assert response.status_code == 200
    assert response.get_json()["completed_date"] == "2026-12-01"


def test_edit_completed_maintenance_preserves_date(
    authenticated_client, maintenance_record
):
    maintenance_record.status = "completed"
    maintenance_record.completed_date = date(2026, 12, 1)
    db.session.commit()

    response = authenticated_client.patch(
        f"{MAINTENANCE_URL}/{maintenance_record.id}",
        json={"cost": 75},
    )

    assert response.status_code == 200
    assert response.get_json()["completed_date"] == "2026-12-01"


def test_reopen_completed_maintenance(
    authenticated_client, maintenance_record
):
    maintenance_record.status = "completed"
    maintenance_record.completed_date = date.today()
    db.session.commit()

    response = authenticated_client.patch(
        f"{MAINTENANCE_URL}/{maintenance_record.id}",
        json={"status": "scheduled"},
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "scheduled"
    assert data["completed_date"] is None


def test_approve_ai_suggestion(
    authenticated_client, ai_suggestion
):
    response = authenticated_client.patch(
        f"{MAINTENANCE_URL}/{ai_suggestion.id}",
        json={
            "status": "scheduled",
            "title": "Inspect front brake pads",
            "due_date": "2027-01-15",
        },
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "scheduled"
    assert data["source"] == "ai"
    assert data["title"] == "Inspect front brake pads"
    assert data["due_date"] == "2027-01-15"


def test_edit_pending_ai_suggestion(
    authenticated_client, ai_suggestion
):
    response = authenticated_client.patch(
        f"{MAINTENANCE_URL}/{ai_suggestion.id}",
        json={"interval": "Every 5,000 miles"},
    )

    assert response.status_code == 200
    assert response.get_json()["status"] == "pending"
    assert response.get_json()["interval"] == "Every 5,000 miles"


def test_update_cannot_override_protected_fields(
    authenticated_client,
    maintenance_record,
    other_asset,
):
    original_asset_id = maintenance_record.asset_id

    response = authenticated_client.patch(
        f"{MAINTENANCE_URL}/{maintenance_record.id}",
        json={
            "title": "Updated maintenance",
            "asset_id": other_asset.id,
            "source": "ai",
        },
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["asset_id"] == original_asset_id
    assert data["source"] == "manual"


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"title": ""},
        {"title": None},
        {"cost": -100},
        {"due_date": "invalid"},
        {"status": "invalid"},
        {"status": "pending"},
        {"completed_date": "2026-12-01"},
        {"asset_id": 999999},
    ],
)
def test_update_maintenance_invalid_input(
    authenticated_client, maintenance_record, payload
):
    response = authenticated_client.patch(
        f"{MAINTENANCE_URL}/{maintenance_record.id}",
        json=payload,
    )

    assert response.status_code == 400
    assert "error" in response.get_json()


def test_update_maintenance_validation_is_atomic(
    authenticated_client, maintenance_record
):
    response = authenticated_client.patch(
        f"{MAINTENANCE_URL}/{maintenance_record.id}",
        json={
            "title": "Changed title",
            "cost": -100,
        },
    )

    assert response.status_code == 400

    db.session.refresh(maintenance_record)

    assert maintenance_record.title == "Oil change"


def test_delete_maintenance(
    authenticated_client, maintenance_record
):
    record_id = maintenance_record.id

    response = authenticated_client.delete(
        f"{MAINTENANCE_URL}/{record_id}"
    )

    assert response.status_code == 204
    assert response.data == b""
    assert db.session.get(MaintenanceRecord, record_id) is None


def test_dismiss_ai_suggestion(
    authenticated_client, ai_suggestion
):
    record_id = ai_suggestion.id

    response = authenticated_client.delete(
        f"{MAINTENANCE_URL}/{record_id}"
    )

    assert response.status_code == 204
    assert db.session.get(MaintenanceRecord, record_id) is None


@pytest.mark.parametrize("method", ["PATCH", "DELETE"])
def test_cannot_modify_other_users_maintenance(
    authenticated_client, other_maintenance_record, method
):
    response = authenticated_client.open(
        f"{MAINTENANCE_URL}/{other_maintenance_record.id}",
        method=method,
        json={"title": "Unauthorized change"},
    )

    assert response.status_code == 404

    db.session.refresh(other_maintenance_record)

    assert other_maintenance_record.title == "Replace air filter"


@pytest.mark.parametrize("method", ["PATCH", "DELETE"])
def test_modify_nonexistent_maintenance(
    authenticated_client, method
):
    response = authenticated_client.open(
        f"{MAINTENANCE_URL}/999999",
        method=method,
        json={"title": "Updated maintenance"},
    )

    assert response.status_code == 404


@pytest.mark.parametrize("method", ["PATCH", "DELETE"])
def test_maintenance_modification_requires_authentication(
    client, maintenance_record, method
):
    response = client.open(
        f"{MAINTENANCE_URL}/{maintenance_record.id}",
        method=method,
    )

    assert response.status_code == 401