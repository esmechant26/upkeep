from unittest.mock import patch

import pytest
from sqlalchemy.exc import SQLAlchemyError

from config import db
from models import MaintenanceRecord

from services.ai_service import (
    AIConfigurationError,
    AIServiceError,
)


AI_SERVICE = (
    "routes.ai.generate_maintenance_recommendations"
)


@pytest.fixture
def recommendations():
    return [
        {
            "title": "Inspect tires",
            "description": "Check tire pressure and tread.",
            "interval": "Monthly",
        },
        {
            "title": "Inspect brakes",
            "description": "Check brake pads and rotors.",
            "interval": "Every 12 months",
        },
    ]


def recommendation_url(asset_id):
    return f"/api/assets/{asset_id}/recommendations"


def test_generate_requires_authentication(
    client,
    asset,
):
    with patch(AI_SERVICE) as mock_generate:
        response = client.post(
            recommendation_url(asset.id)
        )

    assert response.status_code == 401
    mock_generate.assert_not_called()


def test_generate_requires_asset_ownership(
    authenticated_client,
    other_asset,
):
    with patch(AI_SERVICE) as mock_generate:
        response = authenticated_client.post(
            recommendation_url(other_asset.id)
        )

    assert response.status_code == 404
    mock_generate.assert_not_called()


def test_generate_nonexistent_asset(
    authenticated_client,
):
    with patch(AI_SERVICE) as mock_generate:
        response = authenticated_client.post(
            recommendation_url(999999)
        )

    assert response.status_code == 404
    mock_generate.assert_not_called()


def test_generate_recommendations(
    authenticated_client,
    asset,
    recommendations,
):
    with patch(
        AI_SERVICE,
        return_value=recommendations,
    ) as mock_generate:
        response = authenticated_client.post(
            recommendation_url(asset.id)
        )

    assert response.status_code == 201

    data = response.get_json()

    assert len(data) == 2
    assert data[0]["title"] == "Inspect tires"
    assert data[1]["title"] == "Inspect brakes"

    mock_generate.assert_called_once()


def test_recommendations_are_persisted(
    authenticated_client,
    asset,
    recommendations,
):
    with patch(
        AI_SERVICE,
        return_value=recommendations,
    ):
        response = authenticated_client.post(
            recommendation_url(asset.id)
        )

    assert response.status_code == 201

    records = MaintenanceRecord.query.filter_by(
        asset_id=asset.id,
        source="ai",
    ).all()

    assert len(records) == 2

    titles = {record.title for record in records}

    assert titles == {
        "Inspect tires",
        "Inspect brakes",
    }


def test_recommendation_default_fields(
    authenticated_client,
    asset,
    recommendations,
):
    with patch(
        AI_SERVICE,
        return_value=recommendations,
    ):
        response = authenticated_client.post(
            recommendation_url(asset.id)
        )

    assert response.status_code == 201

    for record in response.get_json():
        assert record["status"] == "pending"
        assert record["source"] == "ai"
        assert record["asset_id"] == asset.id
        assert record["due_date"] is None
        assert record["completed_date"] is None
        assert record["cost"] is None


def test_existing_records_passed_to_service(
    authenticated_client,
    asset,
    maintenance_record,
    recommendations,
):
    with patch(
        AI_SERVICE,
        return_value=recommendations,
    ) as mock_generate:
        response = authenticated_client.post(
            recommendation_url(asset.id)
        )

    assert response.status_code == 201

    passed_asset, existing_records = (
        mock_generate.call_args.args
    )

    assert passed_asset.id == asset.id

    assert any(
        record.id == maintenance_record.id
        for record in existing_records
    )


def test_empty_recommendations(
    authenticated_client,
    asset,
):
    with patch(
        AI_SERVICE,
        return_value=[],
    ):
        response = authenticated_client.post(
            recommendation_url(asset.id)
        )

    assert response.status_code == 200
    assert response.get_json() == []

    assert MaintenanceRecord.query.filter_by(
        asset_id=asset.id,
        source="ai",
    ).count() == 0


def test_ai_configuration_error(
    authenticated_client,
    asset,
):
    with patch(
        AI_SERVICE,
        side_effect=AIConfigurationError(
            "Missing API key"
        ),
    ):
        response = authenticated_client.post(
            recommendation_url(asset.id)
        )

    assert response.status_code == 503
    assert "error" in response.get_json()


def test_ai_service_failure(
    authenticated_client,
    asset,
):
    with patch(
        AI_SERVICE,
        side_effect=AIServiceError(
            "External API failure"
        ),
    ):
        response = authenticated_client.post(
            recommendation_url(asset.id)
        )

    assert response.status_code == 502
    assert "error" in response.get_json()

    assert MaintenanceRecord.query.filter_by(
        asset_id=asset.id,
        source="ai",
    ).count() == 0


def test_database_failure_rolls_back(
    authenticated_client,
    asset,
    recommendations,
):
    asset_id = asset.id

    with patch(
        AI_SERVICE,
        return_value=recommendations,
    ):
        with patch.object(
            db.session,
            "commit",
            side_effect=SQLAlchemyError(
                "Database unavailable"
            ),
        ):
            response = authenticated_client.post(
                recommendation_url(asset_id)
            )

    assert response.status_code == 500

    assert MaintenanceRecord.query.filter_by(
        asset_id=asset_id,
        source="ai",
    ).count() == 0


def test_generated_record_can_be_approved(
    authenticated_client,
    asset,
    recommendations,
):
    with patch(
        AI_SERVICE,
        return_value=recommendations,
    ):
        response = authenticated_client.post(
            recommendation_url(asset.id)
        )

    assert response.status_code == 201

    record_id = response.get_json()[0]["id"]

    response = authenticated_client.patch(
        f"/api/maintenance/{record_id}",
        json={"status": "scheduled"},
    )

    assert response.status_code == 200
    assert response.get_json()["status"] == "scheduled"
    assert response.get_json()["source"] == "ai"


def test_generated_record_can_be_dismissed(
    authenticated_client,
    asset,
    recommendations,
):
    with patch(
        AI_SERVICE,
        return_value=recommendations,
    ):
        response = authenticated_client.post(
            recommendation_url(asset.id)
        )

    assert response.status_code == 201

    record_id = response.get_json()[0]["id"]

    response = authenticated_client.delete(
        f"/api/maintenance/{record_id}"
    )

    assert response.status_code == 204

    assert db.session.get(
        MaintenanceRecord,
        record_id,
    ) is None


def test_generated_records_appear_in_maintenance_list(
    authenticated_client,
    asset,
    recommendations,
):
    with patch(
        AI_SERVICE,
        return_value=recommendations,
    ):
        response = authenticated_client.post(
            recommendation_url(asset.id)
        )

    assert response.status_code == 201

    response = authenticated_client.get(
        f"/api/assets/{asset.id}/maintenance"
    )

    assert response.status_code == 200

    records = response.get_json()

    ai_records = [
        record
        for record in records
        if record["source"] == "ai"
    ]

    assert len(ai_records) == 2