"""Loads config.json from $TRIAL_CONCIERGE_HOME, falling back to config.example.json. Stdlib only."""
import json, os
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
WORK = Path(os.environ.get("TRIAL_CONCIERGE_HOME", str(Path.home() / "trial-concierge-work")))


def load(path=None):
    for p in ([Path(path)] if path else []) + [WORK / "config.json", SKILL / "config.example.json"]:
        if p.exists():
            return json.loads(p.read_text())
    raise SystemExit("no config.json found")
