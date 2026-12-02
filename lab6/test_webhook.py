from fastapi.testclient import TestClient
from server_main import app

client = TestClient(app)


def test_registered_webhook():
    response = client.post(
        "/v2/trigger-webhook",
        json={
            "webhook_id": "lab-receiver",
            "message": "test"
        }
    )
    assert response.status_code == 200


def test_unknown_webhook():
    response = client.post(
        "/v2/trigger-webhook",
        json={
            "webhook_id": "unknown-id",
            "message": "test"
        }
    )
    assert response.status_code == 404


def test_extra_target_url_is_rejected():
    response = client.post(
        "/v2/trigger-webhook",
        json={
            "webhook_id": "lab-receiver",
            "message": "test",
            "target_url": "http://127.0.0.1:9000/callback"
        }
    )
    assert response.status_code == 422
