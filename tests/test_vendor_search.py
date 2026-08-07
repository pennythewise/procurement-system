from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_vendor_search_single_match():
    response = client.post("/mock/vendor-search", json={"query": "Acme"})
    assert response.status_code == 200
    data = response.json()
    # Should match at least one vendor; two vendors have Acme in company_name
    assert "matches" in data
    assert len(data["matches"]) == 2
    ids = {m["vendor_id"] for m in data["matches"]}
    assert ids == {"V001", "V002"}


def test_vendor_search_by_registration():
    # Exact match registration number
    response = client.post("/mock/vendor-search", json={"query": "54321"})
    assert response.status_code == 200
    data = response.json()
    assert "matches" in data
    assert len(data["matches"]) == 1
    assert data["matches"][0]["vendor_id"] == "V003"


def test_vendor_search_no_match():
    response = client.post("/mock/vendor-search", json={"query": "Nonexistent"})
    assert response.status_code == 200
    data = response.json()
    assert data["matches"] == []
