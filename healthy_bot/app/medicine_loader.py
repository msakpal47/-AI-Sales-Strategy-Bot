import json
from pathlib import Path
from rapidfuzz import process, fuzz

DATA_PATH = Path(__file__).parent.parent / "data" / "conditions_medicines.json"

def load_conditions():
    if not DATA_PATH.exists():
        return []
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))

def match_condition(user_text: str):
    conditions = load_conditions()
    if not conditions:
        return None

    names = [c["condition"] for c in conditions]
    match = process.extractOne(user_text, names, scorer=fuzz.WRatio)

    if not match or match[1] < 70:
        return None

    return conditions[match[2]]
