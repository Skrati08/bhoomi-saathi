"""SQLite storage for calls, caller profiles, expert reviews and the SMS outbox."""

import json
import os
import sqlite3
import time
from contextlib import contextmanager

DB_PATH = os.getenv("DB_PATH", "bhoomi.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS calls (
    id TEXT PRIMARY KEY,
    started REAL,
    phone TEXT,
    region TEXT,
    lang TEXT,
    need TEXT,
    facts TEXT,
    questions_asked INTEGER DEFAULT 0,
    answer TEXT,
    kb_entry TEXT,
    escalated INTEGER DEFAULT 0,
    followup_due REAL
);
CREATE TABLE IF NOT EXISTS turns (
    call_id TEXT,
    at REAL,
    speaker TEXT,
    text TEXT,
    confidence REAL
);
CREATE TABLE IF NOT EXISTS profiles (
    phone TEXT PRIMARY KEY,
    name TEXT,
    region TEXT,
    crop TEXT,
    lang TEXT
);
CREATE TABLE IF NOT EXISTS reviews (
    call_id TEXT,
    at REAL,
    rating TEXT,
    unnecessary_questions INTEGER,
    note TEXT
);
CREATE TABLE IF NOT EXISTS outbox (
    call_id TEXT,
    at REAL,
    phone TEXT,
    body TEXT,
    status TEXT
);
"""


@contextmanager
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init():
    with db() as conn:
        conn.executescript(SCHEMA)


def save_call(session) -> None:
    with db() as conn:
        conn.execute(
            """INSERT INTO calls (id, started, phone, region, lang, need, facts, questions_asked, answer, kb_entry, escalated, followup_due)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(id) DO UPDATE SET lang=excluded.lang, need=excluded.need, facts=excluded.facts,
               questions_asked=excluded.questions_asked, answer=excluded.answer, kb_entry=excluded.kb_entry,
               escalated=excluded.escalated, followup_due=excluded.followup_due""",
            (session.id, session.started, session.phone, session.region["id"], session.lang, session.need,
             json.dumps(session.facts, ensure_ascii=False), session.questions_asked, session.answer,
             session.kb_entry, int(session.escalated), session.followup_due),
        )


def log_turn(call_id: str, speaker: str, text: str, confidence=None) -> None:
    with db() as conn:
        conn.execute("INSERT INTO turns VALUES (?,?,?,?,?)", (call_id, time.time(), speaker, text, confidence))


def get_profile(phone: str):
    if not phone:
        return None
    with db() as conn:
        row = conn.execute("SELECT * FROM profiles WHERE phone=?", (phone,)).fetchone()
        return dict(row) if row else None


def save_profile(phone: str, name: str, region: str, crop: str, lang: str) -> None:
    with db() as conn:
        conn.execute(
            "INSERT INTO profiles VALUES (?,?,?,?,?) ON CONFLICT(phone) DO UPDATE SET name=excluded.name, "
            "region=excluded.region, crop=COALESCE(excluded.crop, profiles.crop), lang=excluded.lang",
            (phone, name, region, crop, lang),
        )


def queue_sms(call_id: str, phone: str, body: str, status: str) -> None:
    with db() as conn:
        conn.execute("INSERT INTO outbox VALUES (?,?,?,?,?)", (call_id, time.time(), phone, body, status))


def list_calls(limit: int = 50) -> list:
    with db() as conn:
        calls = [dict(r) for r in conn.execute("SELECT * FROM calls ORDER BY started DESC LIMIT ?", (limit,))]
        for call in calls:
            call["facts"] = json.loads(call["facts"] or "{}")
            call["turns"] = [dict(r) for r in conn.execute(
                "SELECT speaker, text, confidence FROM turns WHERE call_id=? ORDER BY at", (call["id"],))]
            call["reviews"] = [dict(r) for r in conn.execute(
                "SELECT rating, unnecessary_questions, note, at FROM reviews WHERE call_id=? ORDER BY at", (call["id"],))]
        return calls


def add_review(call_id: str, rating: str, unnecessary_questions: int, note: str) -> None:
    with db() as conn:
        conn.execute("INSERT INTO reviews VALUES (?,?,?,?,?)", (call_id, time.time(), rating, unnecessary_questions, note))


def outbox(limit: int = 50) -> list:
    with db() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM outbox ORDER BY at DESC LIMIT ?", (limit,))]


def stats() -> dict:
    """Pilot metrics: the 'how would we know' numbers, live from the call log."""
    with db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM calls WHERE answer IS NOT NULL").fetchone()[0]
        avg_q = conn.execute("SELECT AVG(questions_asked) FROM calls WHERE answer IS NOT NULL").fetchone()[0]
        rated = conn.execute("SELECT rating, COUNT(*) FROM reviews GROUP BY rating").fetchall()
        escalated = conn.execute("SELECT COUNT(*) FROM calls WHERE escalated=1").fetchone()[0]
    ratings = {r[0]: r[1] for r in rated}
    reviewed = sum(ratings.values())
    return {
        "answered_calls": total,
        "avg_questions_per_call": round(avg_q or 0, 2),
        "expert_reviews": reviewed,
        "rated_correct_pct": round(100 * ratings.get("correct", 0) / reviewed, 1) if reviewed else None,
        "escalated_to_expert": escalated,
    }
