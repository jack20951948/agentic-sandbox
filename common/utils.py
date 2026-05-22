"""Shared helpers across all examples.

This module wraps the google-genai SDK so each example can stay focused
on one concept. Don't put concept-specific logic here.
"""
import json
import os
import time
from pathlib import Path
from typing import Iterable

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

# --- Client ----------------------------------------------------------------

def get_client() -> genai.Client:
    """Return a single Gen AI client.

    Picks Vertex AI when GOOGLE_GENAI_USE_VERTEXAI=true, otherwise falls
    back to the Gemini Developer API via GEMINI_API_KEY. Either works for
    every example in this sandbox.
    """
    if os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "").lower() == "true":
        return genai.Client(
            vertexai=True,
            project=os.getenv("GOOGLE_CLOUD_PROJECT"),
            location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1"),
        )
    return genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


# --- Models we use across examples -----------------------------------------

FLASH = "gemini-2.5-flash"   # cheap, fast — use for high-volume work
PRO = "gemini-2.5-pro"       # smarter, more expensive — final synthesis
EMBED = "gemini-embedding-001"


# --- Data ------------------------------------------------------------------

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

def load_tickets() -> list[dict]:
    with open(DATA_DIR / "tickets.json", "r", encoding="utf-8") as f:
        return json.load(f)


# --- Cost tracker (toy — not real $ amounts, just relative) ----------------
# Real pricing changes; for the sandbox we use rough relative weights so
# you can SEE the cost difference between approaches.

REL_COST = {
    FLASH: {"in": 1.0, "out": 4.0},
    PRO:   {"in": 8.0, "out": 32.0},
    EMBED: {"in": 0.5, "out": 0.0},
}

class CostTracker:
    def __init__(self):
        self.events: list[dict] = []

    def log(self, model: str, in_tokens: int, out_tokens: int,
            cached_tokens: int = 0, label: str = ""):
        # Cached input tokens are billed at 10% of normal input cost.
        rates = REL_COST.get(model, {"in": 1.0, "out": 4.0})
        billable_in = (in_tokens - cached_tokens) + (cached_tokens * 0.1)
        cost = billable_in * rates["in"] + out_tokens * rates["out"]
        self.events.append({
            "label": label, "model": model,
            "in": in_tokens, "out": out_tokens, "cached": cached_tokens,
            "rel_cost": cost,
        })

    def summary(self) -> str:
        total = sum(e["rel_cost"] for e in self.events)
        lines = [f"{e['label']:<30} {e['model']:<20} in={e['in']:>5} out={e['out']:>4} cached={e['cached']:>5} rel_cost={e['rel_cost']:.1f}"
                 for e in self.events]
        lines.append(f"{'TOTAL':<30} {'':<20} {'':<5} {'':<4} {'':<5}            rel_cost={total:.1f}")
        return "\n".join(lines)
