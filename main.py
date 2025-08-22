#!/usr/bin/env python3
from __future__ import annotations
"""
Entrypoint for the Travel Guide Chatbot (modular version).

Usage:
  python -m app.main --data data/sample_data.json
or
  python main.py --data data/sample_data.json
"""
import argparse
from app.storage import load_data, parse_destinations
from app.bot import TravelBot

def main():
    ap = argparse.ArgumentParser(description="Travel Guide Chatbot (modular)")
    ap.add_argument("--data", default="data/sample_data.json", help="Path to destinations JSON file")
    args = ap.parse_args()

    data = load_data(args.data)
    destinations = parse_destinations(data)
    bot = TravelBot(destinations)

    print("Travel Guide Chatbot — type 'help' for options, 'exit' to quit.\n")
    while True:
        try:
            user = input("You: ").strip()
        except EOFError:
            print("\nEOF — exiting.")
            break
        if not user:
            continue
        if user.lower() in ("exit","quit"):
            print("Bot: Goodbye! Safe travels.")
            break
        reply = bot.respond(user)
        print("Bot:", reply)

if __name__ == "__main__":
    main()
