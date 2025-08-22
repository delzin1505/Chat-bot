from __future__ import annotations
"""
Data models for the travel bot using dataclasses.

Why separate models?
- Keeps types/structures centralized
- Makes it easier to validate / extend later (e.g., with pydantic or marshmallow)
"""
from dataclasses import dataclass, field
from typing import List, Tuple, Optional

@dataclass
class Attraction:
    name: str
    type: str
    duration_hours: float

@dataclass
class Destination:
    name: str
    country: str
    region: str
    best_seasons: List[str]
    tags: List[str]
    avg_daily_budget_usd: List[int]       # [low, high]
    currency: str
    attractions: List[Attraction] = field(default_factory=list)
    foods: List[str] = field(default_factory=list)
    airports: List[str] = field(default_factory=list)
    nearby_daytrips: List[str] = field(default_factory=list)

@dataclass
class UserProfile:
    name: str = "Traveler"
    home_country: str = ""
    currency: str = "USD"
    interests: List[str] = field(default_factory=list)
    budget_daily_usd: Optional[Tuple[int, int]] = None
    season: Optional[str] = None
    traveling_in_month: Optional[int] = None
