from __future__ import annotations
"""
Core travel-planning logic: recommendations, itineraries, packing, etc.
This module has no I/O — perfect for testing.
"""
import random
import re
from datetime import datetime, timedelta
from typing import List, Optional, Tuple

from .models import Destination, Attraction, UserProfile
from .nlu import extract_budget, extract_days, month_to_season

def pretty_money(lo: int, hi: int, currency: str = "USD") -> str:
    return f"{currency} {lo}-{hi}"

class TravelEngine:
    def __init__(self, destinations: List[Destination], profile: Optional[UserProfile] = None):
        self.destinations = destinations
        self.profile = profile or UserProfile()

    # ---------- helpers ----------
    def _season(self) -> str:
        if self.profile.season:
            return self.profile.season
        month = self.profile.traveling_in_month or datetime.now().month
        return month_to_season(month)

    def find_destination(self, name: str) -> Optional[Destination]:
        name = name.lower()
        for d in self.destinations:
            if d.name.lower() == name:
                return d
        # simple fuzzy fallback
        names = [d.name.lower() for d in self.destinations]
        best = max(names, key=lambda n: sum(ch1==ch2 for ch1,ch2 in zip(n, name))) if names else None
        if best and best.startswith(name[:3]):
            for d in self.destinations:
                if d.name.lower() == best:
                    return d
        return None

    # ---------- skills ----------
    def recommend(self, text: str) -> str:
        budget = extract_budget(text) or self.profile.budget_daily_usd
        interests = set(re.findall(r"(beach|history|food|art|museum|museums|nightlife|shopping|culture|nature|relaxation|palaces|temple|fort)",
                                   text.lower()))
        if self.profile.interests:
            interests |= set([i.lower() for i in self.profile.interests])
        season = self._season()

        scored = []
        for d in self.destinations:
            score = 0
            if season in d.best_seasons: score += 2
            score += sum(1 for i in interests if i in [t.lower() for t in d.tags])
            if budget:
                lo, hi = budget
                dlo, dhi = d.avg_daily_budget_usd
                overlap = max(0, min(hi, dhi) - max(lo, dlo))
                if overlap > 0: score += 2
            scored.append((score, d))

        scored.sort(key=lambda x: x[0], reverse=True)
        top = [d for s,d in scored if s>0][:5] or [d for s,d in scored][:3]

        lines = [f"Based on {season} travel"
                 + (f" and budget {pretty_money(*budget)}" if budget else "")
                 + (f", interests {sorted(list(interests))}" if interests else "") + ":"]
        for d in top:
            lo, hi = d.avg_daily_budget_usd
            lines.append(f"• {d.name} ({d.country}) — tags: {', '.join(d.tags)}; "
                         f"best in {', '.join(d.best_seasons)}; daily {pretty_money(lo,hi)}")
        lines.append("Pick one and tell me your days, e.g., '4 days in Tokyo' — I'll craft the itinerary.")
        return "\n".join(lines)

    def itinerary(self, dest: Destination, days: int = 3) -> str:
        attractions = dest.attractions[:]
        random.shuffle(attractions)
        per_day = []
        hpd = 6  # hours per day of planned activities
        idx = 0
        for d in range(days):
            day_plan = []
            total = 0.0
            while idx < len(attractions) and total + attractions[idx].duration_hours <= hpd:
                a = attractions[idx]; idx += 1
                total += a.duration_hours
                day_plan.append(f"{a.name} ({a.type}, ~{a.duration_hours}h)")
            if d == 1 and dest.nearby_daytrips:
                day_plan.append(f"Optional: Day trip to {random.choice(dest.nearby_daytrips)}")
            per_day.append(day_plan or ["Free day: explore local cafés, markets, and neighborhoods."])

        out = [f"Here’s a {days}-day itinerary for {dest.name}:"]
        for i, items in enumerate(per_day, start=1):
            out.append(f" Day {i}:")
            for it in items:
                out.append(f"   - {it}")
        out.append("Want restaurants, transit tips, or a checklist version?")
        return "\n".join(out)

    def packing(self, season_hint: Optional[str], text: str) -> str:
        season = season_hint or self._season()
        items = ["passport/ID", "tickets & confirmations", "phone + charger", "universal adapter", "medications"]
        if season == "Winter":
            items += ["warm jacket", "thermal base layers", "beanie & gloves"]
        elif season == "Summer":
            items += ["light clothes", "sunscreen", "hat", "refillable water bottle"]
        elif season == "Spring":
            items += ["light jacket", "umbrella", "layers"]
        else:
            items += ["cardigan/sweater", "compact umbrella"]
        if re.search(r"beach|swim|snorkel", text.lower()):
            items += ["swimsuit", "flip-flops", "microfiber towel"]
        if re.search(r"hike|trek|trail", text.lower()):
            items += ["trail shoes", "daypack", "rain jacket"]
        return "Suggested packing list (" + season + "):\n- " + "\n- ".join(items)

    def foods(self, dest: Destination) -> str:
        return f"Local foods to try in {dest.name}: " + ", ".join(dest.foods) + "."

    def safety(self, dest: Optional[Destination] = None) -> str:
        generic = [
            "Keep valuables in zipped compartments; be mindful in crowds.",
            "Use registered taxis or rideshare apps; confirm plates before boarding.",
            "Save offline maps and local emergency numbers.",
            "Avoid oversharing your itinerary; keep doc copies."
        ]
        if not dest:
            return "General safety tips:\n- " + "\n- ".join(generic)
        etiquette = "Learn basic greetings; be respectful at temples/shrines where applicable."
        return f"Safety & etiquette for {dest.name}:\n- " + "\n- ".join(generic) + f"\n- {etiquette}"

    def hotels(self, dest: Destination, budget: Optional[Tuple[int,int]]) -> str:
        lo, hi = budget if budget else (dest.avg_daily_budget_usd[0], dest.avg_daily_budget_usd[1])
        samples = [
            ("Central Stay Inn", int((lo+hi)/2), "near the main station — easy transit"),
            ("Riverside Boutique", max(lo, int(0.9*hi)), "cozy rooms; scenic views"),
            ("Budget Capsule Pods", max(20, int(0.5*lo)), "clean, social vibe"),
        ]
        lines = [f"Sample hotels in {dest.name} for {pretty_money(lo, hi)} per night:"]
        for name, price, note in samples:
            lines.append(f"• {name}: ~${price}/night — {note}")
        lines.append("Note: These are mock examples for demo; real apps would integrate a booking API.")
        return "\n".join(lines)

    def flights(self, dest: Destination) -> str:
        month = self.profile.traveling_in_month or datetime.now().month
        depart = datetime(datetime.now().year, month, 10)
        ret = depart + timedelta(days=7)
        sample_fares = [
            ("AirDemo 101", f"{depart:%Y-%m-%d} → {ret:%Y-%m-%d}", random.randint(400, 900)),
            ("SkySample 207", f"{depart:%Y-%m-%d} → {ret:%Y-%m-%d}", random.randint(450, 950)),
        ]
        lines = [f"Mock round-trip fares to {dest.name} (from your nearest major hub), month={depart:%B}:"]
        for carrier, dates, price in sample_fares:
            lines.append(f"• {carrier} — {dates} — approx ${price}")
        lines.append(f"Major airports near {dest.name}: {', '.join(dest.airports)}")
        lines.append("These are sample figures; live search would use a flights API (e.g., Amadeus, Skyscanner).")
        return "\n".join(lines)

    def budget(self, dest: Destination, text: str) -> str:
        lo, hi = dest.avg_daily_budget_usd
        days = extract_days(text) or 3
        total_lo, total_hi = lo*days, hi*days
        return (f"Estimated cost in {dest.name}: daily {pretty_money(lo,hi)} (USD). "
                f"For {days} days: USD {total_lo}-{total_hi} excluding flights.")
