"""Understanding what the caller said.

Rule-based on purpose: it runs with no API keys, works offline, and every
decision can be traced back to a glossary word. A model can be plugged in
later behind the same functions.
"""

import difflib
import json
import re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
GLOSSARY = json.loads((DATA / "glossary.json").read_text(encoding="utf-8"))

DEVANAGARI = re.compile(r"[ऀ-ॿ]")
TELUGU = re.compile(r"[ఀ-౿]")

# Romanised words that strongly hint at a language when the script is Latin.
HINDI_HINTS = {"hai", "hain", "kya", "mera", "meri", "mere", "nahi", "kaise", "kyon", "raha", "rahi", "rahe", "aur", "ko"}
TELUGU_HINTS = {"naa", "nenu", "emi", "em", "cheyyali", "unnayi", "undi", "ledu", "avunu", "kaadu", "enti", "lo", "ki"}

POISON_WORDS = ["poison", "poisoning", "zehar", "jehar", "ज़हर", "जहर", "behosh", "बेहोश", "unconscious",
                "vomiting after spray", "ulti", "उल्टी", "visham", "విషం", "spruha", "స్పృహ"]

NUMERAL_MAP = str.maketrans("०१२३४५६७८९౦౧౨౩౪౫౬౭౮౯", "01234567890123456789")


def normalise(text: str) -> str:
    """Lower-case, convert Indian digits to ASCII and collapse spaces."""
    text = (text or "").translate(NUMERAL_MAP).lower()
    return re.sub(r"\s+", " ", text).strip()


def detect_language(text: str, fallback: str = "en") -> str:
    """Guess the caller's main language from script, then from hint words."""
    if TELUGU.search(text):
        return "te"
    if DEVANAGARI.search(text):
        return "hi"
    words = set(re.findall(r"[a-z]+", normalise(text)))
    hi, te = len(words & HINDI_HINTS), len(words & TELUGU_HINTS)
    if hi > te:
        return "hi"
    if te > hi:
        return "te"
    return fallback


def _term_in(term: str, text: str) -> bool:
    """Whole-word match for Latin terms; substring match for Indic scripts,
    where word boundaries are unreliable because of combining marks."""
    term = term.lower()
    if term.isascii():
        return re.search(r"(?<![a-z])" + re.escape(term) + r"(?![a-z])", text) is not None
    return term in text


def match_slot(slot: str, text: str):
    """Return the value of `slot` mentioned in `text`, or None.

    When several values match, the longest matching term wins, so
    'no insects' beats 'insects' and 'small white' beats 'white'.
    """
    text = normalise(text)
    best, best_len = None, 0
    for value, terms in GLOSSARY.get(slot, {}).items():
        for term in terms:
            if len(term) > best_len and _term_in(term, text):
                best, best_len = value, len(term)
    return best


def detect_command(text: str):
    """Spoken commands that work at any point: repeat, slower, human, language switch."""
    text = normalise(text)
    words = text.split()
    for cmd in ("lang_hi", "lang_te", "lang_en"):
        for term in GLOSSARY["commands"][cmd]:
            # Only treat a bare language name as a command in a short utterance,
            # so "my hindi teacher said..." doesn't switch the language.
            if _term_in(term, text) and (len(words) <= 4 or "speak" in text or "में" in text or "lo" in words):
                return cmd
    for cmd in ("human", "repeat", "slower"):
        for term in GLOSSARY["commands"][cmd]:
            if _term_in(term, text) and len(words) <= 6:
                return cmd
    return None


def is_poisoning(text: str) -> bool:
    text = normalise(text)
    return any(_term_in(w, text) for w in POISON_WORDS)


def classify_need(text: str):
    """crop_problem, miyawaki, sow_now or garden; None when unclear."""
    need = match_slot("need", text)
    if need:
        return need
    if match_slot("symptom", text) or match_slot("insects", text):
        return "crop_problem"
    if match_slot("crop", text):
        return "crop_problem"
    return None


def extract_area_sq_m(text: str):
    """Pull a land size out of speech and convert to square metres.

    Handles '200 square metres', '2000 sq ft', '200 वर्ग मीटर', 'half acre'.
    """
    text = normalise(text)
    if re.search(r"half (an )?acre|आधा एकड़|ara ekaram|అర ఎకరం", text):
        return 2023
    m = re.search(r"(\d+(?:\.\d+)?)\s*(sq\.?\s*ft|square f|feet|foot|फुट|అడుగ|acre|एकड़|ఎకరం|guntha|गुंठा|గుంట)?", text)
    if not m:
        return None
    value, unit = float(m.group(1)), (m.group(2) or "")
    if any(u in unit for u in ("ft", "feet", "foot", "square f", "फुट", "అడుగ")):
        value *= 0.0929
    elif any(u in unit for u in ("acre", "एकड़", "ఎకరం")):
        value *= 4047
    elif any(u in unit for u in ("guntha", "गुंठा", "గుంట")):
        value *= 101.17
    return round(value)


def crop_candidates(text: str, n: int = 2):
    """Closest crop names for a word that didn't match exactly.

    Used when speech confidence is low: instead of guessing, the assistant
    reads the options back ("Did you say chilli or brinjal?").
    """
    words = re.findall(r"\w+", normalise(text))
    vocab = {term: crop for crop, terms in GLOSSARY["crop"].items() for term in terms if term.isascii()}
    scored = {}
    for word in words:
        if len(word) < 4:
            continue
        for term in difflib.get_close_matches(word, vocab.keys(), n=4, cutoff=0.6):
            crop = vocab[term]
            score = difflib.SequenceMatcher(None, word, term).ratio()
            scored[crop] = max(scored.get(crop, 0), score)
    return [c for c, _ in sorted(scored.items(), key=lambda kv: -kv[1])][:n]
