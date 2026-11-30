"""The ask-before-answer conversation engine.

Flow for every call:
  greet -> listen -> classify need -> build checklist -> fill from data
  -> ask only for gaps (max 3, most important first) -> confirm in one line
  -> answer from the knowledge base, timed to the weather -> offer repeat/SMS
  -> consent to remember -> schedule a check-in.

Commands (repeat, slower, speak in Hindi, talk to a person), low-confidence
speech and pesticide emergencies are handled at every step.
"""

import os
import time
import uuid
from dataclasses import dataclass, field

from . import i18n, knowledge, nlu, store, weather

MAX_QUESTIONS = 3
LOW_CONFIDENCE = 0.45      # below this we don't trust the transcript at all
UNSURE_CONFIDENCE = 0.70   # below this we read critical words back before using them
FOLLOWUP_DAYS = 6

# Facts each need depends on, most important first.
CHECKLISTS = {
    "crop_problem": ["symptom", "crop", "insects", "method"],
    "miyawaki": ["area", "water", "slope"],
    "sow_now": ["water_source"],
    "garden": ["sunlight"],
}


def _relevant(need: str, slot: str, facts: dict) -> bool:
    """Skip questions whose answer would not change the advice."""
    if need == "crop_problem" and slot == "insects":
        symptom = facts.get("symptom", {}).get("value")
        return symptom in (None, "leaf_curl")
    return True


@dataclass
class Session:
    region: dict
    lang: str
    phone: str = ""
    name: str = ""
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:10])
    started: float = field(default_factory=time.time)
    state: str = "listen"
    need: str | None = None
    facts: dict = field(default_factory=dict)
    pending: str | None = None
    questions_asked: int = 0
    candidates: list = field(default_factory=list)
    noise_strikes: int = 0
    slow: bool = False
    last_said: str = ""
    answer: str | None = None
    kb_entry: str | None = None
    escalated: bool = False
    followup_due: float | None = None
    sms: str | None = None
    done: bool = False

    # ---------- helpers ----------

    def set_fact(self, slot: str, value, source: str = "caller") -> None:
        if value is None:
            return
        current = self.facts.get(slot)
        # Caller's own words always win over data or profile guesses.
        if current and current["source"] == "caller" and source != "caller":
            return
        self.facts[slot] = {"value": value, "source": source}

    def value(self, slot: str):
        return self.facts.get(slot, {}).get("value")

    def reply(self, text: str) -> dict:
        self.last_said = text
        store.log_turn(self.id, "assistant", text)
        store.save_call(self)
        return {
            "call_id": self.id,
            "say": text,
            "lang": self.lang,
            "slow": self.slow,
            "state": self.state,
            "need": self.need,
            "facts": self.facts,
            "questions_asked": self.questions_asked,
            "sms": self.sms,
            "done": self.done,
        }

    # ---------- start ----------

    def greet(self) -> dict:
        self._fill_from_data()
        profile = store.get_profile(self.phone)
        if profile:
            self.name = self.name or profile.get("name") or ""
            if profile.get("crop"):
                self.set_fact("crop", profile["crop"], source="profile")
                crop = i18n.label("crop", profile["crop"], self.lang)
                return self.reply(i18n.say("greet_back", self.lang, name=self.name, crop=crop))
        return self.reply(i18n.say("greet_new", self.lang))

    def _fill_from_data(self) -> None:
        r = self.region
        self.set_fact("district", f'{r["district"]}, {r["state"]}', source="data")
        self.set_fact("soil", r["soil"], source="data")
        self.set_fact("rainfall", r["rainfall"], source="data")
        self.set_fact("terrain", r["terrain"], source="data")
        self.set_fact("season", knowledge.current_season(), source="data")

    # ---------- each caller turn ----------

    def handle(self, text: str, confidence: float | None = None) -> dict:
        text = (text or "").strip()
        store.log_turn(self.id, "caller", text, confidence)

        if nlu.is_poisoning(text):
            self.escalated = True
            self.state = "emergency"
            return self.reply(i18n.say("poison", self.lang))

        if confidence is not None and confidence < LOW_CONFIDENCE or not text:
            self.noise_strikes += 1
            key = "noise" if self.noise_strikes < 2 else "noise_again"
            return self.reply(i18n.say(key, self.lang))
        self.noise_strikes = 0

        command = nlu.detect_command(text)
        if command:
            return self._command(command)

        spoken = nlu.detect_language(text, fallback=self.lang)
        if spoken != self.lang and not text.isascii():
            self.lang = spoken  # follow the caller when they switch script/language

        if self.state == "clarify_crop":
            return self._clarify_crop(text)
        if self.state == "confirm":
            return self._confirm(text)
        if self.state == "offer":
            return self._offer(text)
        if self.state == "consent":
            return self._consent(text)
        if self.state == "wrapup":
            if nlu.match_slot("yesno", text) == "no":
                self.done = True
                self.state = "done"
                return self.reply(i18n.say("bye", self.lang))
            self._reset_for_new_question()
        return self._listen(text, confidence)

    def _command(self, command: str) -> dict:
        if command == "repeat":
            return self.reply(self.last_said or i18n.say("nothing_to_repeat", self.lang))
        if command == "slower":
            self.slow = True
            return self.reply(i18n.say("slower_ok", self.lang) + " " + self.last_said)
        if command == "human":
            self.escalated = True
            return self.reply(i18n.say("human", self.lang, kvk=self.region["kvk"]))
        self.lang = command.split("_")[1]
        follow = self._question_text(self.pending) if self.pending else i18n.say("greet_new", self.lang)
        return self.reply(i18n.say("lang_ok", self.lang) + " " + follow)

    def _listen(self, text: str, confidence) -> dict:
        if not self.need:
            self.need = nlu.classify_need(text)
        # Pull every fact the caller mentioned, whatever we asked.
        for slot in ("crop", "symptom", "insects", "method", "slope", "sunlight", "water_source"):
            self.set_fact(slot, nlu.match_slot(slot, text))
        if self.need == "miyawaki" or self.pending == "area":
            self.set_fact("area", nlu.extract_area_sq_m(text))
        if self.pending == "water" or self.need == "miyawaki":
            self.set_fact("water", nlu.match_slot("water", text))

        # An answer we could not map still counts: mark it unknown instead of asking again.
        if self.pending and self.pending not in self.facts:
            self.set_fact(self.pending, "unknown")
        self.pending = None

        if not self.need:
            return self.reply(i18n.say("unclear_need", self.lang))

        # Unsure transcript and no crop recognised: read options back rather than guess.
        if (self.need == "crop_problem" and "crop" not in self.facts and confidence is not None
                and confidence < UNSURE_CONFIDENCE):
            self.candidates = nlu.crop_candidates(text)
            if self.candidates:
                self.state = "clarify_crop"
                return self.reply(self._did_you_say())

        return self._next_step()

    def _did_you_say(self) -> str:
        names = [i18n.label("crop", c, self.lang) for c in self.candidates]
        if len(names) >= 2:
            return i18n.say("did_you_say", self.lang, a=names[0], b=names[1])
        return i18n.say("did_you_say_one", self.lang, a=names[0])

    def _clarify_crop(self, text: str) -> dict:
        crop = nlu.match_slot("crop", text)
        if not crop and nlu.match_slot("yesno", text) == "yes" and self.candidates:
            crop = self.candidates[0]
        self.set_fact("crop", crop or "unknown")
        self.state = "listen"
        return self._next_step()

    def missing_slots(self) -> list:
        return [s for s in CHECKLISTS.get(self.need, [])
                if s not in self.facts and _relevant(self.need, s, self.facts)]

    def _next_step(self) -> dict:
        missing = self.missing_slots()
        if missing and self.questions_asked < MAX_QUESTIONS:
            self.pending = missing[0]
            self.questions_asked += 1
            self.state = "ask"
            return self.reply(self._question_text(self.pending))
        self.state = "confirm"
        return self.reply(i18n.say("confirm", self.lang, facts=self.fact_summary()))

    def _question_text(self, slot: str) -> str:
        return i18n.say(f"ask_{slot}", self.lang)

    def fact_summary(self) -> str:
        parts = []
        for slot in CHECKLISTS.get(self.need, []):
            value = self.value(slot)
            if value in (None, "unknown"):
                continue
            if slot == "area":
                parts.append(f"{value} m²")
            else:
                parts.append(i18n.label(slot, value, self.lang))
        return ", ".join(parts) or self.region["district"]

    def _confirm(self, text: str) -> dict:
        answer = nlu.match_slot("yesno", text)
        if answer == "no":
            # Drop what the caller told us and listen again; data facts stay.
            self.facts = {k: v for k, v in self.facts.items() if v["source"] != "caller"}
            self.state = "listen"
            return self.reply(i18n.say("confirm_fix", self.lang))
        if answer != "yes":
            # They added something instead of yes/no: take it in and re-confirm.
            for slot in CHECKLISTS.get(self.need, []):
                self.set_fact(slot, nlu.match_slot(slot, text) if slot != "area" else nlu.extract_area_sq_m(text))
            return self.reply(i18n.say("confirm", self.lang, facts=self.fact_summary()))
        return self._answer()

    # ---------- answers ----------

    def _answer(self) -> dict:
        builders = {
            "crop_problem": self._answer_crop,
            "miyawaki": self._answer_miyawaki,
            "sow_now": self._answer_sow,
            "garden": self._answer_garden,
        }
        body = builders[self.need]()
        self.answer = body
        self.state = "offer"
        return self.reply(body + " " + i18n.say("sms_offer", self.lang))

    def _weather_line(self) -> str:
        outlook = weather.rain_outlook(self.region["lat"], self.region["lon"])
        if not outlook["available"]:
            self.set_fact("forecast", "unavailable", source="data")
            return i18n.say("weather_unknown", self.lang)
        days = outlook["rain_in_days"]
        self.set_fact("forecast", f"rain in {days} day(s)" if days else "no rain for 3 days", source="data")
        if days:
            return i18n.say("rain_soon", self.lang, days=days)
        return i18n.say("no_rain", self.lang)

    def _answer_crop(self) -> str:
        entry = knowledge.find_crop_problem(self.value("symptom"), self.value("insects"))
        if not entry:
            self.escalated = True
            return i18n.say("no_kb", self.lang, kvk=self.region["kvk"])
        self.kb_entry = entry["id"]
        lang = self.lang
        steps_by_method = entry.get(self.value("method") or "organic") or entry["organic"]
        steps = steps_by_method.get(lang) or steps_by_method["en"]
        lines = [entry["diagnosis"].get(lang) or entry["diagnosis"]["en"], i18n.say("steps_intro", lang)]
        lines += [i18n.say("step_n", lang, n=i + 1, text=s) for i, s in enumerate(steps[:3])]
        lines.append(self._weather_line())
        lines.append(entry["watch"].get(lang) or entry["watch"]["en"])
        return " ".join(lines)

    def _answer_miyawaki(self) -> str:
        area = self.value("area")
        area = area if isinstance(area, (int, float)) and area > 0 else 100
        species = knowledge.species_for(self.region["zone"])
        hilly = "hill" in self.region["terrain"]
        slope_tip = ""
        if self.value("slope") == "slope" or (self.value("slope") in (None, "unknown") and hilly):
            rain = i18n.label("rain_level", self.region["rainfall"], self.lang)
            slope_tip = i18n.say("slope_tip", self.lang, rain=rain)
        water_tip = i18n.say("water_tip_no" if self.value("water") == "no" else "water_tip_yes", self.lang)
        self.kb_entry = f"miyawaki-{self.region['zone']}"
        return i18n.say(
            "miyawaki_plan", self.lang, area=round(area), saplings=round(area * 3), slope_tip=slope_tip,
            canopy=", ".join(species["canopy"]), tree=", ".join(species["tree"]),
            sub_tree=", ".join(species["sub_tree"]), shrub=", ".join(species["shrub"]), water_tip=water_tip,
        )

    def _answer_sow(self) -> str:
        season = self.value("season")
        crops = self.region.get(f"{season}_crops") or self.region["rabi_crops"]
        water = self.value("water_source")
        self.kb_entry = f"sow-{self.region['id']}-{season}"
        return i18n.say(
            "sow_plan", self.lang, season=i18n.label("season", season, self.lang), district=self.region["district"],
            soil=self.region["soil"], water=i18n.label("water_source", water, self.lang) if water not in (None, "unknown") else "",
            crops=", ".join(crops),
        )

    def _answer_garden(self) -> str:
        self.kb_entry = "garden-sunlight"
        return i18n.say("garden_partial" if self.value("sunlight") == "partial" else "garden_full", self.lang)

    # ---------- after the answer ----------

    def _offer(self, text: str) -> dict:
        wants_sms = "sms" in text.lower() or "एसएमएस" in text or nlu.match_slot("yesno", text) == "yes"
        prefix = ""
        if wants_sms:
            self.sms = self.answer
            status = "sent" if os.getenv("SMS_API_KEY") else "key not set: SMS shown on screen only"
            store.queue_sms(self.id, self.phone, self.answer, status)
            prefix = i18n.say("sms_sent", self.lang) + " "
        self.state = "consent"
        return self.reply(prefix + i18n.say("consent", self.lang))

    def _consent(self, text: str) -> dict:
        if nlu.match_slot("yesno", text) == "yes":
            crop = self.value("crop")
            store.save_profile(self.phone or self.id, self.name, self.region["id"],
                               crop if crop not in (None, "unknown") else None, self.lang)
            self.followup_due = time.time() + FOLLOWUP_DAYS * 86400
            reply = i18n.say("consent_yes", self.lang)
        else:
            reply = i18n.say("consent_no", self.lang)
        self.state = "wrapup"
        return self.reply(reply)

    def _reset_for_new_question(self) -> None:
        self.facts = {k: v for k, v in self.facts.items() if v["source"] != "caller"}
        self.need, self.pending, self.questions_asked = None, None, 0
        self.answer, self.kb_entry, self.sms = None, None, None
        self.state = "listen"


SESSIONS: dict[str, Session] = {}


def start(region_id: str, lang: str | None = None, phone: str = "", name: str = "") -> dict:
    region = knowledge.get_region(region_id)
    session = Session(region=region, lang=lang if lang in i18n.LANGS else region["lang"], phone=phone, name=name)
    SESSIONS[session.id] = session
    return session.greet()


def turn(call_id: str, text: str, confidence: float | None = None) -> dict:
    session = SESSIONS.get(call_id)
    if not session:
        raise KeyError(call_id)
    return session.handle(text, confidence)
