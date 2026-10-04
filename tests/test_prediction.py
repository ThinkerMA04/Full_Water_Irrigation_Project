from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_prediction_endpoint():
    response = client.post(
        "/api/v1/irrigation/predict",
        json={
            "soil_moisture": 40,
            "temperature": 25,
            "humidity": 60,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert "pump_on" in body
    assert "model_loaded" in body