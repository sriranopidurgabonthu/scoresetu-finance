import io
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_list_and_get_personas() -> None:
    resp = client.get("/api/personas")
    assert resp.status_code == 200
    personas = resp.json()
    assert len(personas) == 3
    ids = {p["id"] for p in personas}
    assert ids == {"persona_student", "persona_gig", "persona_kirana"}

    detail = client.get("/api/personas/persona_student")
    assert detail.status_code == 200
    body = detail.json()
    assert body["profile"]["masked_account"].startswith("XXXX")
    assert len(body["transactions_preview"]) > 0


def test_score_requires_consent() -> None:
    resp = client.post(
        "/api/score",
        json={"persona_id": "persona_student", "consent_granted": False, "lang": "en"},
    )
    assert resp.status_code == 400


def test_score_all_personas_and_languages() -> None:
    for pid, lang in [
        ("persona_student", "en"),
        ("persona_gig", "hi"),
        ("persona_kirana", "te"),
    ]:
        resp = client.post(
            "/api/score",
            json={"persona_id": pid, "consent_granted": True, "lang": lang},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert 300 <= data["score"] <= 900
        assert data["risk_band"] in ("Low", "Medium", "High")
        assert data["confidence"] in ("Low", "Medium", "High")
        assert len(data["roadmap"]) == 3
        assert data["audit_id"] is not None


def test_simulate_updates_score() -> None:
    base_resp = client.post(
        "/api/score",
        json={"persona_id": "persona_gig", "consent_granted": True, "lang": "en"},
    )
    base_data = base_resp.json()

    sim_resp = client.post(
        "/api/simulate",
        json={
            "base_features": base_data["features"],
            "overrides": {
                "bill_timeliness_ratio": 0.98,
                "min_monthly_balance": 4500.0,
                "low_balance_days": 0,
            },
            "lang": "en",
        },
    )
    assert sim_resp.status_code == 200
    sim_data = sim_resp.json()
    assert 300 <= sim_data["simulated_score"] <= 900
    assert sim_data["delta"] == sim_data["simulated_score"] - sim_data["base_score"]


def test_csv_upload_and_validation() -> None:
    bad_csv = b"foo,bar\n1,2\n"
    bad_resp = client.post(
        "/api/upload",
        files={"file": ("bad.csv", io.BytesIO(bad_csv), "text/csv")},
    )
    assert bad_resp.status_code == 400

    good_csv = (
        "date,amount,direction,category,account_number\n"
        "2026-10-01,15000,credit,income,123456789012\n"
        "2026-10-05,4000,debit,rent,123456789012\n"
        "2026-10-12,700,debit,utility,123456789012\n"
    ).encode("utf-8")
    good_resp = client.post(
        "/api/upload",
        files={"file": ("txns.csv", io.BytesIO(good_csv), "text/csv")},
    )
    assert good_resp.status_code == 200
    up = good_resp.json()
    assert up["txn_count"] == 3
    assert len(up["warnings"]) > 0  # thin file warning


def test_audit_and_fairness_endpoints() -> None:
    audit_resp = client.get("/api/audit?limit=10")
    assert audit_resp.status_code == 200
    assert len(audit_resp.json()) >= 1

    fair_resp = client.get("/api/fairness")
    assert fair_resp.status_code == 200
    fair = fair_resp.json()
    assert "groups" in fair
    assert set(fair["groups"].keys()) == {"occupation", "gender", "region"}
