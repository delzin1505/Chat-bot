from __future__ import annotations
"""
Lightweight NLU: intent & entity extraction using regex + heuristics.
Designed to be explainable and easily replaceable by a full NLP stack later.
"""
import re
from difflib import get_close_matches
from typing import List, Optional, Tuple

SEASONS = ["Winter", "Spring", "Summer", "Fall"]

INTENTS = {
    "greet": r"\b(hi|hello|hey|namaste|yo)\b",
    "goodbye": r"\b(bye|goodbye|see you|exit|quit)\b",
    "help": r"\b(help|what can you do|menu|options)\b",
    "set_profile": r"\b(my name is|call me|i am from|my currency is)\b",
    "recommend": r"\b(recommend|suggest|where should i go|ideas for|destination)\b",
    "itinerary": r"\b(itinerary|plan my trip|day plan|schedule)\b",
    "packing": r"\b(pack|packing list|what to bring)\b",
    "food": r"\b(food|eat|specialties|cuisine)\b",
    "safety": r"\b(safe|safety|scam|avoid)\b",
    "hotel": r"\b(hotel|stay|accommodation)\b",
    "flight": r"\b(flight|fly|airfare|airport)\b",
    "budget": r"\b(budget|how much|cost|expensive|cheap)\b",
}

def detect_intent(text: str) -> str:
    t = text.lower()
    for name, pattern in INTENTS.items():
        if re.search(pattern, t):
            return name
    if extract_days(t):
        return "itinerary"
    return "recommend"

def extract_budget(text: str) -> Optional[Tuple[int, int]]:
    """Extract budget ranges like '$100-200', 'under 150', 'around 80' (USD)."""
    text = text.lower().replace(",", "")
    m = re.search(r"\$(\d+)\s*[-to]+\s*\$(\d+)", text)
    if m:
        lo, hi = int(m.group(1)), int(m.group(2))
        if lo > hi: lo, hi = hi, lo
        return (lo, hi)
    m = re.search(r"(under|below|max|upto|up to)\s*\$?(\d+)", text)
    if m:
        return (0, int(m.group(2)))
    m = re.search(r"(around|about|~)\s*\$?(\d+)", text)
    if m:
        v = int(m.group(2)); return (int(v*0.8), int(v*1.2))
    m = re.search(r"\$?(\d+)\s*-\s*\$?(\d+)", text)
    if m:
        lo, hi = int(m.group(1)), int(m.group(2))
        if lo > hi: lo, hi = hi, lo
        return (lo, hi)
    return None

def extract_days(text: str) -> Optional[int]:
    m = re.search(r"(\d+)\s*(day|days|d)\b", text.lower())
    return int(m.group(1)) if m else None

def month_to_season(month: int) -> str:
    if month in (12,1,2): return "Winter"
    if month in (3,4,5): return "Spring"
    if month in (6,7,8): return "Summer"
    return "Fall"

def fuzzy_find(name: str, options: List[str], cutoff: float = 0.75) -> Optional[str]:
    matches = get_close_matches(name, options, n=1, cutoff=cutoff)
    return matches[0] if matches else None

def extract_destination(text: str, destinations: List[str]) -> Optional[str]:
    t = text.lower()
    for n in destinations:
        if n.lower() in t:
            return n
    tokens = re.findall(r"[a-zA-Z]+", t)
    for span in range(3,0,-1):
        for i in range(0, len(tokens)-span+1):
            cand = " ".join(tokens[i:i+span])
            m = fuzzy_find(cand, [n.lower() for n in destinations], cutoff=0.82)
            if m:
                return m.title()
    return None
