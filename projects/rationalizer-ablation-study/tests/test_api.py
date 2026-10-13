from fastapi.testclient import TestClient

from rationalizer_app.main import app


def test_conditions_endpoint_lists_five_conditions():
    response = TestClient(app).get("/api/conditions")
    assert response.status_code == 200
    assert set(response.json()) == {"A0", "A1", "A2", "A3", "A4"}


def test_front_page_is_available():
    response = TestClient(app).get("/")
    assert response.status_code == 200
    assert "Rationalizer study prototype" in response.text
