#!/usr/bin/env python3
"""Minimal Gemini Decision 2 (gemini-decision-2) client. Standard library only.

Sends one text input plus typed questions (noul, choice, score) to the
Gemini Decisions API and prints the JSON response.

Usage:
  export GEMINI_API_KEY=...            # from Google AI Studio
  python3 decision2.py --input evidence.txt --questions questions.json
  python3 decision2.py --check        # confirm the key and model respond

questions.json example:
  {
    "bucket": {
      "type": "choice",
      "instructions": "Which AI-nativeness bucket fits this person's evidence?",
      "criteria": {"ai_native": "...", "bolt_on": "...", "incremental": "...", "unacceptable": "..."}
    },
    "builds_systems": {
      "type": "noul",
      "instructions": "Does this person build or ship agents or automations themselves?"
    }
  }
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/decisions"
MODEL = "gemini-decision-2"


def decide(text: str, questions: dict, api_key: str, tries: int = 3, timeout: int = 120) -> dict:
    payload = {
        "model": MODEL,
        "input": [{"type": "text", "text": text}],
        "questions": questions,
    }
    last = ""
    for attempt in range(tries):
        req = urllib.request.Request(
            ENDPOINT,
            data=json.dumps(payload).encode(),
            headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read().decode(errors='ignore')[:300]}"
            if e.code in (400, 401, 403, 404):
                break
        except Exception as e:  # network errors
            last = repr(e)
        time.sleep(2 + attempt * 3)
    raise SystemExit(f"Decision 2 call failed: {last}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", help="text file with the evidence or transcript")
    ap.add_argument("--questions", help="JSON file with the questions dict")
    ap.add_argument("--check", action="store_true", help="send one tiny test question")
    args = ap.parse_args()

    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        raise SystemExit("Set GEMINI_API_KEY first (create one at https://aistudio.google.com/apikey).")

    if args.check:
        out = decide(
            "The team shipped an internal agent that drafts weekly reports.",
            {"shipped": {"type": "noul", "instructions": "Does the text describe something the team shipped?"}},
            key,
        )
    else:
        if not (args.input and args.questions):
            ap.error("--input and --questions are required unless --check is used")
        with open(args.input, encoding="utf-8") as f:
            text = f.read()
        with open(args.questions, encoding="utf-8") as f:
            questions = json.load(f)
        out = decide(text, questions, key)
    json.dump(out, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
