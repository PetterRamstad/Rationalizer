from fastapi.testclient import TestClient

from rationalizer_app.main import app


def test_conditions_endpoint_lists_five_conditions():
    response = TestClient(app).get("/api/conditions")
    assert response.status_code == 200
    assert set(response.json()) == {"A0", "A1", "A2", "A3", "A4"}


def test_front_page_is_available_and_frames_user_outcomes():
    response = TestClient(app).get("/")
    assert response.status_code == 200
    assert "user-effects study prototype" in response.text
    assert "You may leave your initial explanation blank" in response.text
    assert "Your experience (brief ratings)" in response.text


def test_response_endpoint_stores_user_effects_payload():
    client = TestClient(app)
    payload = {
        "participant_code": "SYNTHETIC-API-001",
        "condition": "A0",
        "item_id": "Q1",
        "item_text": "Statement",
        "rating": 4,
        "self_input_to_model": "",
        "pre_display_text": "",
        "final_text": "",
        "selected_rationales": ["Example suggestion"],
        "not_selected_rationales": ["Other suggestion"],
        "outcome_ratings": {"agency": 4, "effort": 3},
        "time_to_first_character_ms": None,
        "reflection_wait_ms": 15000,
        "generation_ms": 100,
        "elapsed_ms": 16000,
    }
    response = client.post("/api/response", json=payload)
    assert response.status_code == 200
    assert response.json()["derived"]["rationale_participation"] is True
    assert response.json()["derived"]["selected_suggestion_count"] == 1


def test_blank_text_and_no_selected_suggestions_are_not_counted_as_participation():
    client = TestClient(app)
    payload = {
        "participant_code": "SYNTHETIC-API-002",
        "condition": "A3",
        "item_id": "Q2",
        "item_text": "Statement",
        "rating": 3,
        "self_input_to_model": "",
        "pre_display_text": "",
        "final_text": "",
        "selected_rationales": [],
        "not_selected_rationales": ["Candidate A", "Candidate B"],
        "outcome_ratings": {"agency": "NA", "effort": None},
        "time_to_first_character_ms": None,
        "reflection_wait_ms": 0,
        "generation_ms": 450,
        "elapsed_ms": 1200,
    }
    response = client.post("/api/response", json=payload)
    assert response.status_code == 200
    assert response.json()["derived"]["rationale_participation"] is False
    assert response.json()["derived"]["selected_suggestion_count"] == 0
