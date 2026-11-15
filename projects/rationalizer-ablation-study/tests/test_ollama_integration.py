import asyncio
import csv
import io
import json as json_module
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient

from analysis.ollama_smoke_test import EXPECTED_MODEL, run_smoke_test
from rationalizer_app import generator, main
from rationalizer_app.conditions import get_condition
from rationalizer_app.schemas import GenerateRequest


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


class FakeAsyncClient:
    instances = []

    def __init__(self, timeout):
        self.timeout = timeout
        self.url = None
        self.body = None
        type(self).instances.append(self)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        return False

    async def post(self, url, json):
        self.url = url
        self.body = json
        return FakeResponse(
            {
                "model": self.body["model"],
                "message": {
                    "content": json_module.dumps(
                        {
                            "rationales": [
                                "The displayed feedback helped clarify the next step.",
                                "I could find the information needed for this fictional task.",
                                "The interaction gave me a reason for my rating.",
                            ]
                        }
                    )
                },
            }
        )


def sample_request():
    return GenerateRequest(
        participant_code="SYNTHETIC-OLLAMA-TEST-001",
        condition="A0",
        item_id="Q1",
        item_text="The booking process was easy to understand.",
        rating=4,
        task_context="SYNTHETIC_CONTEXT_MARKER",
        behavior_notes="SYNTHETIC_ACTION_MARKER",
        self_input="SYNTHETIC_SELF_INPUT_MARKER",
    )


def test_ollama_adapter_uses_selected_exact_tag_and_chat_json_contract(monkeypatch):
    FakeAsyncClient.instances.clear()
    monkeypatch.setattr(
        generator,
        "settings",
        SimpleNamespace(
            generator="ollama",
            ollama_model=EXPECTED_MODEL,
            ollama_base_url="http://127.0.0.1:11434",
        ),
    )
    monkeypatch.setattr(generator.httpx, "AsyncClient", FakeAsyncClient)

    rationales, metadata = asyncio.run(
        generator.generate(sample_request(), get_condition("A0"))
    )

    client = FakeAsyncClient.instances[-1]
    assert client.url == "http://127.0.0.1:11434/api/chat"
    assert client.body["model"] == EXPECTED_MODEL
    assert client.body["stream"] is False
    assert client.body["format"] == "json"
    assert client.body["options"]["temperature"] == 0.2
    prompt = client.body["messages"][1]["content"]
    assert "SYNTHETIC_CONTEXT_MARKER" in prompt
    assert "SYNTHETIC_ACTION_MARKER" in prompt
    assert "SYNTHETIC_SELF_INPUT_MARKER" in prompt
    assert len(rationales) == 3
    assert all(value.strip() for value in rationales)
    assert metadata == {
        "provider": "ollama",
        "model": EXPECTED_MODEL,
        "study_data_eligible": False,
    }


@pytest.mark.parametrize(
    "content", ['["one","two","three"]', '"a string"', "null", "42"]
)
def test_rationale_parser_rejects_valid_json_that_is_not_an_object(content):
    with pytest.raises(ValueError, match="JSON object"):
        generator.parse_rationales(content)


def test_ollama_status_requires_exact_installed_tag_and_keeps_research_disabled(
    monkeypatch,
):
    class TagsClient:
        def __init__(self, timeout):
            self.timeout = timeout

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, traceback):
            return False

        async def get(self, url):
            assert url == "http://127.0.0.1:11434/api/tags"
            return FakeResponse({"models": [{"name": EXPECTED_MODEL}]})

    monkeypatch.setattr(
        main,
        "settings",
        SimpleNamespace(
            generator="ollama",
            ollama_model=EXPECTED_MODEL,
            ollama_base_url="http://127.0.0.1:11434",
            llm_model="",
            llm_base_url="http://127.0.0.1:8001/v1",
        ),
    )
    monkeypatch.setattr(main.httpx, "AsyncClient", TagsClient)

    with TestClient(main.app) as client:
        response = client.get("/api/model/status")

    assert response.status_code == 200
    body = response.json()
    assert body["provider"] == "ollama"
    assert body["configured_model"] == EXPECTED_MODEL
    assert body["configured_model_installed"] is True
    assert body["ready_for_synthetic_testing"] is True
    assert body["ready_for_research"] is False


def test_smoke_test_checks_one_synthetic_generation_and_exported_event():
    code = "SYNTHETIC-OLLAMA-SMOKE-001"
    metadata = {
        "provider": "ollama",
        "model": EXPECTED_MODEL,
        "study_data_eligible": False,
    }
    output = {"generator": metadata, "rationales": ["one", "two", "three"]}
    stream = io.StringIO()
    writer = csv.DictWriter(
        stream,
        fieldnames=[
            "event_id",
            "timestamp_utc",
            "participant_code",
            "condition_code",
            "item_id",
            "event_type",
            "payload_json",
        ],
    )
    writer.writeheader()
    writer.writerow(
        {
            "event_id": "1",
            "timestamp_utc": "2026-10-15T12:00:00+00:00",
            "participant_code": code,
            "condition_code": "A0",
            "item_id": "Q1",
            "event_type": "generation",
            "payload_json": json_module.dumps(
                {"generator": metadata, "rationales": output["rationales"]}
            ),
        }
    )
    csv_text = stream.getvalue()

    def handler(request):
        if request.url.path == "/api/model/status":
            return httpx.Response(
                200,
                json={
                    "provider": "ollama",
                    "configured_model": EXPECTED_MODEL,
                    "ollama_reachable": True,
                    "configured_model_installed": True,
                    "ready_for_synthetic_testing": True,
                    "ready_for_research": False,
                },
            )
        if request.url.path == "/api/session/start":
            body = json_module.loads(request.content)
            assert body["participant_code"] == code
            return httpx.Response(
                200,
                json={
                    "participant_code": code,
                    "schedule": [
                        {"condition_code": "A0", "item_id": "Q1", "position": 0}
                    ],
                    "next_index": 0,
                    "complete": False,
                },
            )
        if request.url.path == "/api/generate":
            body = json_module.loads(request.content)
            assert body["participant_code"] == code
            assert body["condition"] == "A0"
            assert body["self_input"].startswith("SYNTHETIC_SMOKE_INPUT")
            return httpx.Response(
                200,
                json={
                    "rationales": output["rationales"],
                    "generation_ms": 14500,
                    "generator": metadata,
                },
            )
        if request.url.path == "/api/admin/login":
            credentials = json_module.loads(request.content)
            assert credentials == {
                "username": "test-admin",
                "password": "test-password",
            }
            return httpx.Response(
                200,
                json={"authenticated": True, "username": "test-admin"},
                headers={
                    "set-cookie": (
                        "rationalizer_admin=synthetic-session; Path=/; "
                        "HttpOnly; SameSite=strict"
                    )
                },
            )
        if request.url.path == "/researcher/export.csv":
            if "rationalizer_admin=synthetic-session" not in request.headers.get(
                "cookie", ""
            ):
                return httpx.Response(401, json={"detail": "Admin login required."})
            return httpx.Response(
                200, text=csv_text, headers={"Content-Type": "text/csv"}
            )
        return httpx.Response(404)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result = run_smoke_test(
            client,
            base_url="http://rationalizer.test",
            expected_model=EXPECTED_MODEL,
            participant_code=code,
            admin_username="test-admin",
            admin_password="test-password",
        )

    assert result["status"] == "passed"
    assert result["synthetic_only"] is True
    assert result["model"] == EXPECTED_MODEL
    assert result["rationale_count"] == 3
    assert result["generation_event_exported"] is True
    assert result["ready_for_research"] is False


@pytest.mark.parametrize("reported_model", ["llama3.1:8b", None])
def test_ollama_adapter_rejects_missing_or_different_reported_model(
    monkeypatch, reported_model
):
    class WrongModelClient(FakeAsyncClient):
        async def post(self, url, json):
            response = await super().post(url, json)
            response.payload["model"] = reported_model
            return response

    monkeypatch.setattr(
        generator,
        "settings",
        SimpleNamespace(
            generator="ollama",
            ollama_model=EXPECTED_MODEL,
            ollama_base_url="http://127.0.0.1:11434",
        ),
    )
    monkeypatch.setattr(generator.httpx, "AsyncClient", WrongModelClient)

    with pytest.raises(RuntimeError, match="expected exact tag"):
        asyncio.run(generator.generate(sample_request(), get_condition("A0")))
