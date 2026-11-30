"""HTTP API and static web app for Bhoomi Saathi.

Runs with no secret keys. Optional keys only switch on extras:
  WISPR_API_KEY  Wispr Flow speech-to-text, called from the server so the key
                 never reaches the browser (otherwise the browser's built-in
                 speech recognition is used)
  SMS_API_KEY    real SMS delivery (otherwise the recap is shown on screen)
"""

import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import engine, knowledge, store, stt

STATIC = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(title="Bhoomi Saathi", version="0.1.0")
store.init()


class StartRequest(BaseModel):
    region: str = "guntur"
    lang: str | None = None
    phone: str = ""
    name: str = ""
    lat: float | None = None
    lon: float | None = None


class TurnRequest(BaseModel):
    call_id: str
    text: str = ""
    confidence: float | None = Field(default=None, ge=0, le=1)


class ReviewRequest(BaseModel):
    rating: str = Field(pattern="^(correct|partly|wrong)$")
    unnecessary_questions: int = Field(default=0, ge=0, le=3)
    note: str = ""


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/status")
def status():
    """Which optional keys are set. The app works fully without any of them."""
    def state(var, without):
        return {"set": bool(os.getenv(var)), "without_key": without}

    return {
        "WISPR_API_KEY": state("WISPR_API_KEY", "key not set: using the browser's built-in speech recognition"),
        "SMS_API_KEY": state("SMS_API_KEY", "key not set: SMS recap is shown on screen instead of sent"),
        "weather": {"set": True, "without_key": "Open-Meteo needs no key; offline falls back gracefully"},
    }


@app.get("/api/regions")
def regions():
    return [
        {k: r[k] for k in ("id", "district", "state", "lang", "soil", "rainfall", "terrain")}
        for r in knowledge.REGIONS.values()
    ]


@app.post("/api/call/start")
def call_start(req: StartRequest):
    region = req.region
    if req.lat is not None and req.lon is not None:
        region = knowledge.nearest_region(req.lat, req.lon)["id"]
    return engine.start(region, req.lang, req.phone.strip(), req.name.strip())


@app.post("/api/call/turn")
def call_turn(req: TurnRequest):
    try:
        return engine.turn(req.call_id, req.text, req.confidence)
    except KeyError:
        raise HTTPException(404, "Call not found. Start a new call.")


@app.post("/api/transcribe")
async def transcribe(request: Request, lang: str = "en", call_id: str = ""):
    """Browser sends 16 kHz mono WAV bytes; the server calls Wispr Flow with its own key."""
    if not stt.enabled():
        raise HTTPException(503, "key not set: WISPR_API_KEY")
    audio = await request.body()
    try:
        return stt.transcribe(audio, lang, call_id)
    except stt.SttError as e:
        raise HTTPException(502, str(e))


@app.get("/api/calls")
def calls(limit: int = 50):
    return store.list_calls(limit)


@app.post("/api/calls/{call_id}/review")
def review(call_id: str, req: ReviewRequest):
    store.add_review(call_id, req.rating, req.unnecessary_questions, req.note)
    return {"ok": True}


@app.get("/api/outbox")
def sms_outbox():
    return store.outbox()


@app.get("/api/stats")
def stats():
    return store.stats()


@app.get("/review")
def review_page():
    return FileResponse(STATIC / "review.html")


app.mount("/", StaticFiles(directory=STATIC, html=True), name="static")
