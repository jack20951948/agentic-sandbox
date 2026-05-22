"""01 — System Prompt & Template Prompts

Demonstrates how a system prompt + a template prompt with a fixed output
schema produces consistent structured extraction.

We run the same raw ticket through three different system prompts and
compare results. The third one uses Gemini's structured-output (JSON
schema) feature, which is the production-grade approach.

Run:
    python -m 01_system_prompt.main
"""
import json
import sys
from pathlib import Path

# Allow running as module or script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from google.genai import types

from common import get_client, load_tickets, FLASH, CostTracker


# ---------------------------------------------------------------------------
# Three system prompts, increasing in specificity
# ---------------------------------------------------------------------------

PROMPT_A_LOOSE = """\
You are a helpful assistant. Read engineering bug tickets and tell me
what's going on.
"""

PROMPT_B_ROLE_PLUS_FORMAT = """\
You are a triage engineer for embedded display systems.

For each ticket, return a JSON object with these fields:
- component (string)
- severity (one of: low, medium, high, critical)
- likely_root_cause (string, one sentence)
- recommended_action (string, one sentence)

Output ONLY the JSON object. No prose.
"""

PROMPT_C_ROLE_FORMAT_FEWSHOT = """\
You are a triage engineer for embedded display systems with deep
familiarity with DisplayPort, eDP, Panel Replay/PSR, backlight, and
power-management features.

Classify the ticket and extract structured fields. Use these severity
definitions:
- critical: system unusable, data loss, or hardware risk
- high: feature broken for many users; clear regression
- medium: feature degraded but workaround exists
- low: cosmetic or rare-edge case

Example:
Input: "Panel briefly flickers during boot logo display."
Output: {"component": "display", "severity": "low", "likely_root_cause": "Driver brings panel up before clocks fully settle.", "recommended_action": "Delay first scanout by ~50ms after panel power-on."}

Now classify the next ticket.
"""


# JSON schema for structured output — guarantees the shape
TICKET_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "component": {"type": "STRING"},
        "severity": {"type": "STRING", "enum": ["low", "medium", "high", "critical"]},
        "likely_root_cause": {"type": "STRING"},
        "recommended_action": {"type": "STRING"},
    },
    "required": ["component", "severity", "likely_root_cause", "recommended_action"],
}


def run_extraction(client, system_prompt: str, ticket_text: str,
                   use_schema: bool, label: str, tracker: CostTracker):
    """One extraction call. Returns the raw response text."""
    cfg_args = {"system_instruction": system_prompt}
    if use_schema:
        cfg_args["response_mime_type"] = "application/json"
        cfg_args["response_schema"] = TICKET_SCHEMA

    response = client.models.generate_content(
        model=FLASH,
        contents=ticket_text,
        config=types.GenerateContentConfig(**cfg_args),
    )

    usage = response.usage_metadata
    tracker.log(
        model=FLASH,
        in_tokens=usage.prompt_token_count or 0,
        out_tokens=usage.candidates_token_count or 0,
        label=label,
    )
    return response.text


def main():
    client = get_client()
    tickets = load_tickets()
    sample = tickets[10]  # T-011, memory bandwidth alarm
    ticket_text = f"Title: {sample['title']}\nBody: {sample['body']}"

    tracker = CostTracker()

    print("=" * 70)
    print("TICKET INPUT")
    print("=" * 70)
    print(ticket_text)

    for label, prompt, use_schema in [
        ("A: loose role only",          PROMPT_A_LOOSE, False),
        ("B: role + format",            PROMPT_B_ROLE_PLUS_FORMAT, False),
        ("C: role + schema + few-shot", PROMPT_C_ROLE_FORMAT_FEWSHOT, True),
    ]:
        print("\n" + "=" * 70)
        print(label)
        print("=" * 70)
        out = run_extraction(client, prompt, ticket_text, use_schema, label, tracker)
        # Pretty-print if it's JSON
        try:
            print(json.dumps(json.loads(out), indent=2))
        except Exception:
            print(out)

    print("\n" + "=" * 70)
    print("COST SUMMARY (relative units, not real $)")
    print("=" * 70)
    print(tracker.summary())

    print("\n" + "=" * 70)
    print("What to notice")
    print("=" * 70)
    print("""\
- Prompt A returns useful prose but inconsistent shape — unusable downstream.
- Prompt B returns JSON but may drift in field names or values.
- Prompt C uses response_schema for guaranteed shape AND a few-shot for
  consistent severity calibration. This is what you'd ship.
- Token costs are roughly equal here — the win from C is reliability, not
  cost. Reliability is the precondition for downstream automation.
""")


if __name__ == "__main__":
    main()
