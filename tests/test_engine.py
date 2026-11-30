import os
import sys
from pathlib import Path

os.environ["WEATHER_OFFLINE"] = "1"
os.environ["DB_PATH"] = str(Path(__file__).parent / "test.db")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest  # noqa: E402

from app import engine, nlu, store  # noqa: E402


@pytest.fixture(autouse=True)
def fresh_db():
    db = Path(os.environ["DB_PATH"])
    if db.exists():
        db.unlink()
    store.init()
    yield
    if db.exists():
        db.unlink()


def run(region, lang, lines, confidence=0.9):
    reply = engine.start(region, lang)
    for line in lines:
        reply = engine.turn(reply["call_id"], line, confidence)
    return reply


def test_telugu_chilli_asks_only_missing_facts_then_confirms():
    reply = run("guntur", "te", ["Naa mirapa aakulu mudatha vastunnayi, em spray cheyyali?", "తెల్ల పురుగులు", "organic"])
    assert reply["state"] == "confirm"
    assert reply["questions_asked"] == 2  # crop and symptom were already said, so not asked
    facts = {k: v["value"] for k, v in reply["facts"].items()}
    assert facts["crop"] == "chilli" and facts["symptom"] == "leaf_curl"
    assert facts["insects"] == "yes_white" and facts["method"] == "organic"
    assert reply["facts"]["soil"]["source"] == "data"


def test_answer_comes_from_knowledge_base_in_callers_language():
    reply = run("guntur", "te", ["mirapa aakulu mudatha", "తెల్ల పురుగులు", "organic", "అవును"])
    assert reply["state"] == "offer"
    assert "వేప నూనె" in reply["say"]  # neem oil, in Telugu
    call = store.list_calls()[0]
    assert call["kb_entry"] == "leaf-curl-sucking-pests"


def test_never_more_than_three_questions():
    reply = run("guntur", "en", ["my plants have a problem", "hmm", "not sure", "maybe", "I don't know"])
    assert reply["questions_asked"] <= 3


def test_insects_question_skipped_when_it_would_not_change_the_answer():
    reply = run("guntur", "en", ["my tomato leaves are turning yellow", "organic"])
    assert reply["state"] == "confirm"
    assert "insects" not in reply["facts"]


def test_hindi_miyawaki_plan_uses_area_slope_and_region():
    reply = run("papum-pare", "hi", ["हम स्कूल में मियावाकी जंगल लगाना चाहते हैं", "लगभग 200 वर्ग मीटर, हल्की ढलान",
                                     "बच्चे और माली पानी देंगे", "हाँ"])
    assert "600" in reply["say"]  # three saplings per square metre
    assert "मेड़" in reply["say"]  # contour bunds on a slope
    assert "Hollong" in reply["say"]


def test_low_confidence_asks_to_repeat_instead_of_guessing():
    reply = engine.start("guntur", "en")
    reply = engine.turn(reply["call_id"], "chilli leaves curling", 0.2)
    assert "say it again" in reply["say"]
    reply = engine.turn(reply["call_id"], "chilli leaves curling", 0.2)
    assert "noisy" in reply["say"]
    assert "crop" not in reply["facts"]


def test_unsure_crop_is_read_back_as_a_choice():
    reply = engine.start("guntur", "en")
    reply = engine.turn(reply["call_id"], "my chilly plant has spots", 0.6)
    assert reply["state"] == "clarify_crop"
    assert "chilli" in reply["say"]
    reply = engine.turn(reply["call_id"], "yes", 0.9)
    assert reply["facts"]["crop"]["value"] == "chilli"


def test_commands_work_mid_call():
    reply = engine.start("guntur", "en")
    cid = reply["call_id"]
    reply = engine.turn(cid, "my brinjal has holes", 0.9)
    question = reply["say"]
    assert engine.turn(cid, "repeat", 0.9)["say"] == question
    assert engine.turn(cid, "slower", 0.9)["slow"] is True
    switched = engine.turn(cid, "speak in hindi", 0.9)
    assert switched["lang"] == "hi"
    assert engine.turn(cid, "talk to a person", 0.9)["say"].startswith("मैं आपको")


def test_caller_switching_script_switches_reply_language():
    reply = engine.start("gurugram", "en")
    reply = engine.turn(reply["call_id"], "मेरे टमाटर की पत्तियां पीली हो रही हैं", 0.9)
    assert reply["lang"] == "hi"


def test_poisoning_is_an_emergency():
    reply = engine.start("guntur", "en")
    reply = engine.turn(reply["call_id"], "my brother feels unconscious after spraying, poison", 0.9)
    assert "108" in reply["say"]


def test_returning_caller_is_remembered_with_consent():
    first = engine.start("guntur", "en", phone="9000000001", name="Lakshmi")
    for line in ["chilli leaves curling", "white insects", "organic", "yes", "no", "yes"]:
        first = engine.turn(first["call_id"], line, 0.9)
    again = engine.start("guntur", "en", phone="9000000001")
    assert "Lakshmi" in again["say"] and "chilli" in again["say"]
    assert again["facts"]["crop"]["source"] == "profile"


def test_nlu_area_units():
    assert nlu.extract_area_sq_m("about 200 square metres") == 200
    assert nlu.extract_area_sq_m("2000 sq ft") == 186
    assert nlu.extract_area_sq_m("half acre") == 2023


def test_language_detection():
    assert nlu.detect_language("నా మిరప") == "te"
    assert nlu.detect_language("मेरी फसल") == "hi"
    assert nlu.detect_language("mera khet kya karu", "en") == "hi"
    assert nlu.detect_language("naa polam lo emi cheyyali", "en") == "te"
