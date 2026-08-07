import json
import datetime
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

# Helper to generate a base request dict used in tests.

def base_request(overrides=None):
    data = {
        "request_id": "PR-2026-00001",
        "category": "IT",
        "request_type": "Hardware",
        "requester_id": "user123",
        "budget_amount": 5000,
        "funding_type": "Internal",
        "outsourcing_flag": False,
        "single_source_flag": False,
        "urgency_level": "Normal",
    }
    if overrides:
        data.update(overrides)
    return data


def test_valid_request():
    response = client.post("/validate-pr", json=base_request())
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["errors"] == []


def test_missing_mandatory_field():
    # Remove a mandatory field (request_id)
    payload = base_request({"request_id": None})
    response = client.post("/validate-pr", json=payload)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is False
    assert "Missing mandatory field: request_id" in json_data["errors"]


def test_business_rule_budget_limit():
    # Exceed budget amount for internal funding
    payload = base_request({"budget_amount": 20000, "funding_type": "Internal"})
    response = client.post("/validate-pr", json=payload)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is False
    assert "Budget amount cannot exceed 10000 for internal funding" in json_data["errors"]


def test_outsourcing_without_vendor():
    # outsourcing_flag true but vendor_id missing
    payload = base_request({"outsourcing_flag": True, "vendor_id": None})
    response = client.post("/validate-pr", json=payload)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is False
    assert "Vendor ID required for outsourcing requests" in json_data["errors"]


def test_high_urgency_requires_target_date():
    # High urgency without a target_end_date
    payload = base_request({"urgency_level": "High", "target_end_date": None})
    response = client.post("/validate-pr", json=payload)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is False
    assert "Target end date required for high urgency requests" in json_data["errors"]
