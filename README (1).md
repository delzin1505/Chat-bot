# Travel Guide Chatbot — Modular, Detailed Python Project

This project is a **fully offline**, modular travel guide chatbot implemented in Python, structured for clarity and future extension.

## Highlights
- Clear separation of concerns (`models`, `nlu`, `engine`, `bot`, `storage`).
- Explainable rule-based NLU for intents/entities (easy to replace with spaCy/HF later).
- Recommendation engine that scores destinations based on **season, interests, and budget overlap**.
- Itinerary generator (3–5 days), packing list by season + activities, mock hotel/flight suggestions, budget estimator.
- Minimal CLI interface; ready to embed in a web API or GUI later.

## Layout
```
travel_guide_chatbot_pro/
  app/
    __init__.py
    models.py      # dataclasses for Destination, Attraction, UserProfile
    storage.py     # JSON loading/parsing → Destination objects
    nlu.py         # intent + entity extraction (regex + heuristics)
    engine.py      # pure business logic (recommendations, itineraries, etc.)
    bot.py         # orchestrates NLU + engine + session profile
  data/
    sample_data.json
  main.py          # CLI entrypoint
  README.md
```

## Quick start
```bash
# From this folder:
python main.py --data data/sample_data.json
```

**Try these** inside the bot:
- `recommend beach and food destinations in Summer under $120`
- `3-day itinerary for Tokyo`
- `budget for 5 days in Goa`
- `hotel options in Paris under $150`
- `what to eat in Jaipur`
- `packing list for Bali (beach + hike)`

## Extending the bot
- **Add destinations**: edit `data/sample_data.json` and rerun.
- **Swap NLU**: replace functions in `app/nlu.py` with a real NLP model; `bot.py` APIs won't change.
- **Expose as API**: wrap `TravelBot.respond()` in FastAPI/Flask routes.
- **Persist memory**: serialize `UserProfile` to disk per user/session.
