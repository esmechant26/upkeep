import json

from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest
from openai import OpenAIError

from services.ai_service import (
    AIConfigurationError,
    AIServiceError,
    build_asset_context,
    generate_maintenance_recommendations,
    get_openai_client,
    validate_recommendations,
)


@pytest.fixture
def sample_asset():
    return SimpleNamespace(
        name="Ford Maverick",
        category="Vehicle",
        make="Ford",
        model="Maverick",
        year=2026,
        usage="Daily driving and hauling tools",
    )


@pytest.fixture
def valid_payload():
    return {
        "recommendations": [
            {
                "title": "Inspect tires",
                "description": "Check tire tread and pressure.",
                "interval": "Monthly",
            }
        ]
    }


def test_build_asset_context(sample_asset):
    context = build_asset_context(sample_asset)

    assert context["name"] == "Ford Maverick"
    assert context["make"] == "Ford"
    assert context["year"] == 2026
    assert context["existing_maintenance"] == []


def test_context_includes_existing_records(sample_asset):
    record = SimpleNamespace(
        title="Oil change",
        interval="Every 5,000 miles",
        status="scheduled",
    )

    context = build_asset_context(
        sample_asset,
        [record],
    )

    assert context["existing_maintenance"][0]["title"] == (
        "Oil change"
    )


def test_missing_api_key(monkeypatch):
    monkeypatch.delenv(
        "OPENAI_API_KEY",
        raising=False,
    )

    with pytest.raises(AIConfigurationError):
        get_openai_client()


def test_valid_recommendations(valid_payload):
    result = validate_recommendations(valid_payload)

    assert len(result) == 1
    assert result[0]["title"] == "Inspect tires"


def test_empty_recommendations():
    result = validate_recommendations(
        {"recommendations": []}
    )

    assert result == []


@pytest.mark.parametrize(
    "payload",
    [
        None,
        [],
        {},
        {"recommendations": "invalid"},
        {"recommendations": [None]},
        {"recommendations": [{}]},
    ],
)
def test_invalid_payloads(payload):
    with pytest.raises(AIServiceError):
        validate_recommendations(payload)


@pytest.mark.parametrize(
    "field,value",
    [
        ("title", ""),
        ("title", "a" * 121),
        ("description", ""),
        ("description", "a" * 1001),
        ("interval", ""),
        ("interval", "a" * 121),
        ("title", 123),
        ("interval", None),
    ],
)
def test_invalid_fields(
    valid_payload,
    field,
    value,
):
    valid_payload["recommendations"][0][field] = value

    with pytest.raises(AIServiceError):
        validate_recommendations(valid_payload)


def test_duplicate_recommendations(valid_payload):
    recommendation = valid_payload["recommendations"][0]

    valid_payload["recommendations"].append(
        recommendation.copy()
    )

    result = validate_recommendations(valid_payload)

    assert len(result) == 1


def test_too_many_recommendations(valid_payload):
    valid_payload["recommendations"] *= 9

    with pytest.raises(AIServiceError):
        validate_recommendations(valid_payload)


def test_generate_recommendations(
    sample_asset,
    valid_payload,
):
    mock_client = Mock()

    mock_client.responses.create.return_value = (
        SimpleNamespace(
            status="completed",
            output_text=json.dumps(valid_payload),
        )
    )

    with patch(
        "services.ai_service.get_openai_client",
        return_value=mock_client,
    ):
        result = generate_maintenance_recommendations(
            sample_asset
        )

    assert len(result) == 1
    assert result[0]["title"] == "Inspect tires"

    mock_client.responses.create.assert_called_once()


def test_existing_tasks_are_excluded(
    sample_asset,
    valid_payload,
):
    mock_client = Mock()

    mock_client.responses.create.return_value = (
        SimpleNamespace(
            status="completed",
            output_text=json.dumps(valid_payload),
        )
    )

    existing_record = SimpleNamespace(
        title="inspect tires",
        interval="Monthly",
        status="scheduled",
    )

    with patch(
        "services.ai_service.get_openai_client",
        return_value=mock_client,
    ):
        result = generate_maintenance_recommendations(
            sample_asset,
            [existing_record],
        )

    assert result == []


def test_invalid_json_response(sample_asset):
    mock_client = Mock()

    mock_client.responses.create.return_value = (
        SimpleNamespace(
            status="completed",
            output_text="Invalid JSON",
        )
    )

    with patch(
        "services.ai_service.get_openai_client",
        return_value=mock_client,
    ):
        with pytest.raises(AIServiceError):
            generate_maintenance_recommendations(
                sample_asset
            )


def test_incomplete_response(sample_asset):
    mock_client = Mock()

    mock_client.responses.create.return_value = (
        SimpleNamespace(
            status="incomplete",
            output_text="",
        )
    )

    with patch(
        "services.ai_service.get_openai_client",
        return_value=mock_client,
    ):
        with pytest.raises(AIServiceError):
            generate_maintenance_recommendations(
                sample_asset
            )


def test_openai_api_failure(sample_asset):
    mock_client = Mock()

    mock_client.responses.create.side_effect = (
        OpenAIError("API unavailable")
    )

    with patch(
        "services.ai_service.get_openai_client",
        return_value=mock_client,
    ):
        with pytest.raises(AIServiceError):
            generate_maintenance_recommendations(
                sample_asset
            )