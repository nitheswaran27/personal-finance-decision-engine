from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


def create_client(tmp_path: Path, monkeypatch) -> TestClient:
    db_path = tmp_path / "audit.sqlite"
    monkeypatch.setenv("AUDIT_DB_PATH", str(db_path))
    return TestClient(app)


def test_generate_refusal_and_audit(tmp_path, monkeypatch) -> None:
    with create_client(tmp_path, monkeypatch) as client:
        payload = {
            "age": 30,
            "monthly_income": 1000.0,
            "monthly_expenses": 1200.0,
            "emergency_fund_months": 0,
            "risk_tolerance": "low",
            "horizon_years": 2,
        }
        response = client.post("/plan/generate", json=payload)
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "refused"
        assert body["allocations"] == []
        assert body["audit_id"] > 0

        audit_response = client.get(f"/audit/{body['audit_id']}")
        assert audit_response.status_code == 200
        audit_body = audit_response.json()
        assert audit_body["id"] == body["audit_id"]
        assert audit_body["response"]["status"] == "refused"
        assert any(issue["severity"] == "BLOCK" for issue in audit_body["issues"])


def test_generate_ok_and_deterministic(tmp_path, monkeypatch) -> None:
    with create_client(tmp_path, monkeypatch) as client:
        payload = {
            "age": 40,
            "monthly_income": 5000.0,
            "monthly_expenses": 3000.0,
            "emergency_fund_months": 3,
            "risk_tolerance": "medium",
            "horizon_years": 10,
        }
        response = client.post("/plan/generate", json=payload)
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "ok"
        assert body["audit_id"] > 0
        allocations = body["allocations"]
        assert sum(item["percentage"] for item in allocations) == 100
        assert {item["asset_class"] for item in allocations} == {
            "cash",
            "debt",
            "equity",
        }

        second_response = client.post("/plan/generate", json=payload)
        assert second_response.status_code == 200
        second_body = second_response.json()
        assert second_body["allocations"] == allocations
