"""Speech-to-text through the Wispr Flow REST API.

The API key stays on the server: it is read from the WISPR_API_KEY
environment variable and is never sent to the browser, logged, or
returned in any response. Without a key the browser's built-in speech
recognition is used instead, so the app still starts and works.

Docs: https://api-docs.wisprflow.ai/rest_api_transcribe
"""

import base64
import os

import httpx

from .nlu import GLOSSARY

WISPR_URL = os.getenv("WISPR_API_URL", "https://platform-api.wisprflow.ai/api/v1/dash/api")
MAX_AUDIO_BYTES = 25 * 1024 * 1024  # Wispr's documented limit (also 6 minutes)


class SttError(Exception):
    """A transcription failure that is safe to show to the caller (never contains the key)."""


def enabled() -> bool:
    return bool(os.getenv("WISPR_API_KEY"))


def farm_dictionary(limit: int = 150) -> list:
    """Local farm words (mirapa, మిరప, mirchi...) sent as dictionary context,
    so the recogniser spells crop, pest and soil names the way callers say them."""
    words = []
    for slot in ("crop", "symptom", "insects", "need"):
        for terms in GLOSSARY.get(slot, {}).values():
            words.extend(t for t in terms if " " not in t)
    seen, out = set(), []
    for w in words:
        if w not in seen:
            seen.add(w)
            out.append(w)
    return out[:limit]


def transcribe(wav_bytes: bytes, lang: str, call_id: str = "") -> dict:
    """Send 16 kHz mono WAV audio to Wispr Flow and return {'text', 'detected_language'}."""
    key = os.getenv("WISPR_API_KEY")
    if not key:
        raise SttError("key not set: WISPR_API_KEY")
    if not wav_bytes:
        raise SttError("No audio received.")
    if len(wav_bytes) > MAX_AUDIO_BYTES:
        raise SttError("Audio is too long. Please speak for less than a minute at a time.")

    payload = {
        "audio": base64.b64encode(wav_bytes).decode("ascii"),
        # One language forces it; Wispr's docs say autodetection is less accurate.
        "language": [lang] if lang in ("en", "hi", "te") else ["en"],
        "context": {
            "app": {"name": "Bhoomi Saathi", "type": "other"},
            "dictionary_context": farm_dictionary(),
            "user_identifier": call_id,
        },
    }
    try:
        resp = httpx.post(
            WISPR_URL,
            json=payload,
            headers={"Authorization": f"Bearer {key}"},
            timeout=30,
        )
    except httpx.HTTPError:
        raise SttError("Could not reach the speech service. Please try again.")

    if resp.status_code == 401:
        raise SttError("The speech service rejected the API key.")
    if resp.status_code == 413:
        raise SttError("Audio is too long. Please speak for less than a minute at a time.")
    if resp.status_code >= 400:
        raise SttError(f"The speech service returned an error ({resp.status_code}).")

    data = resp.json()
    return {
        "text": (data.get("text") or "").strip(),
        "detected_language": data.get("detected_language"),
        "engine": "wispr",
    }
