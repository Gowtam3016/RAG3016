from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"


def test_chat_returns_recommendation():
    r = client.post("/api/v1/chat", json={
        "message": "I need a vibration monitoring solution for industrial machinery "
                   "in high-temperature environments with real-time data acquisition."
    })
    assert r.status_code == 200
    body = r.json()
    assert body["recommended_products"], "expected at least one recommendation"
    assert body["recommended_products"][0]["confidence_score"] > 0
    assert body["snapshot_date"]


def test_chat_rejects_empty_message():
    r = client.post("/api/v1/chat", json={"message": "   "})
    assert r.status_code == 400


def test_analytics_endpoint():
    client.post("/api/v1/chat", json={"message": "wireless data logger for predictive maintenance"})
    r = client.get("/api/v1/analytics")
    assert r.status_code == 200
    assert r.json()["queries_processed"] >= 1
