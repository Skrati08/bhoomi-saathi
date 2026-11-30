"""Wispr Flow integration tests. The real API is replaced with a fake, so these
run offline and never use a real key."""

import io
import json
import os
import sys
import wave
from pathlib import Path

os.environ["WEATHER_OFFLINE"] = "1"
os.environ["DB_PATH"] = str(Path(__file__).parent / "test_stt.db")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import httpx  # noqa: E402
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import stt  # noqa: E402
from app.main import app  # noqa: E402

FAKE_KEY = "sk_test_not_a_real_key"


def wav_bytes(seconds=0.5):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(b"\x00\x00" * int(16000 * seconds))
    return buf.getvalue()


class FakeWispr:
    def __init__(self, status=200, body=None):
        self.status, self.body, self.calls = status, body or {}, []

    def __call__(self, url, json=None, headers=None, timeout=None):
        self.calls.append({"url": url, "json": json, "headers": headers})
        return httpx.Response(self.status, json=self.body, request=httpx.Request("POST", url))


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("WISPR_API_KEY", FAKE_KEY)
    return TestClient(app)


def test_app_starts_and_reports_key_not_set_without_key(monkeypatch):
    monkeypatch.delenv("WISPR_API_KEY", raising=False)
    c = TestClient(app)
    status = c.get("/api/status").json()
    assert status["WISPR_API_KEY"]["set"] is False
    assert "key not set" in status["WISPR_API_KEY"]["without_key"]
    r = c.post("/api/transcribe?lang=hi", content=wav_bytes())
    assert r.status_code == 503 and "key not set" in r.json()["detail"]


def test_transcribe_sends_wav_language_and_farm_dictionary(client, monkeypatch):
    fake = FakeWispr(body={"id": "x", "text": " मिर्च की पत्तियां मुड़ रही हैं ", "detected_language": "hi"})
    monkeypatch.setattr(stt.httpx, "post", fake)
    r = client.post("/api/transcribe?lang=hi&call_id=abc", content=wav_bytes(), headers={"Content-Type": "audio/wav"})
    assert r.status_code == 200
    assert r.json()["text"] == "मिर्च की पत्तियां मुड़ रही हैं"
    sent = fake.calls[0]
    assert sent["url"].startswith("https://platform-api.wisprflow.ai/")
    assert sent["headers"]["Authorization"] == f"Bearer {FAKE_KEY}"
    assert sent["json"]["language"] == ["hi"]
    assert "mirapa" in sent["json"]["context"]["dictionary_context"]
    assert sent["json"]["audio"]  # base64 WAV


def test_key_never_appears_in_any_response(client, monkeypatch):
    monkeypatch.setattr(stt.httpx, "post", FakeWispr(status=401))
    for r in (client.post("/api/transcribe?lang=te", content=wav_bytes()), client.get("/api/status")):
        assert FAKE_KEY not in r.text
    assert "rejected the API key" in client.post("/api/transcribe", content=wav_bytes()).json()["detail"]


def test_network_failure_gives_a_friendly_error(client, monkeypatch):
    def boom(*a, **k):
        raise httpx.ConnectError("down")
    monkeypatch.setattr(stt.httpx, "post", boom)
    r = client.post("/api/transcribe?lang=en", content=wav_bytes())
    assert r.status_code == 502 and "try again" in r.json()["detail"]


def test_empty_audio_is_rejected(client):
    r = client.post("/api/transcribe?lang=en", content=b"")
    assert r.status_code == 502 and "No audio" in r.json()["detail"]
