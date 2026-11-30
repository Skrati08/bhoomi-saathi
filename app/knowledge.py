"""Curated knowledge base and region data.

Answers come only from data/knowledge.json, never from free generation, so
every spoken answer can be traced to an entry and reviewed by an expert.
"""

import json
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
KB = json.loads((DATA / "knowledge.json").read_text(encoding="utf-8"))
REGIONS = {r["id"]: r for r in json.loads((DATA / "regions.json").read_text(encoding="utf-8"))["regions"]}


def get_region(region_id: str) -> dict:
    return REGIONS.get(region_id) or REGIONS["guntur"]


def nearest_region(lat: float, lon: float) -> dict:
    """Pick the seeded district closest to a GPS point (rough, flat-earth distance is fine here)."""
    return min(REGIONS.values(), key=lambda r: (r["lat"] - lat) ** 2 + (r["lon"] - lon) ** 2)


def find_crop_problem(symptom: str, insects):
    """Return the first knowledge entry whose match rule fits, or None."""
    for entry in KB["crop_problems"]:
        rule = entry["match"]
        if rule.get("symptom") != symptom:
            continue
        allowed = rule.get("insects")
        if allowed is not None and insects not in allowed:
            continue
        return entry
    return None


def species_for(zone: str) -> dict:
    return KB["miyawaki_species"].get(zone) or KB["miyawaki_species"]["ap"]


def current_season(today: date | None = None) -> str:
    """Indian cropping season by month: kharif Jun-Sep, rabi Oct-Feb, zaid Mar-May."""
    month = (today or date.today()).month
    if 6 <= month <= 9:
        return "kharif"
    if month >= 10 or month <= 2:
        return "rabi"
    return "zaid"
