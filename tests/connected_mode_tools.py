#!/usr/bin/env python3
"""Check Connected mode tool ids and free/paid marks against Gateway tools.ts.

Reads each SKILL.md "## Connected mode" table and compares every tool id and
its mark to price.mode in the Gateway's tool catalog file (not public).
`free` must be marked "free". `flat` and `vendor_markup` must be marked
"paid, uses credits". Exits non-zero when an id is missing or a mark disagrees.
Pass a local catalog file path as the first argument, or set GATEWAY_TOOLS_TS.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT_GLOBS = [
    "seo-ops",
    "outbound-engine",
    "lead-dossier",
    "sales-pipeline",
    "commenter-talent-scan",
    "revenue-intelligence",
    "sales-playbook",
    "yt-competitive-analysis",
    "content-eval",
    "monday-reel-ideas",
    "conversion-ops",
    "growth-engine",
    "closed-loop-analytics-upgrade",
    "growth-signal-charts",
]
# Optional: GitHub contents API path to the catalog file, set by maintainers who can read it.
API_PATH = os.environ.get("GATEWAY_TOOLS_API_PATH", "")
SECTION_RE = re.compile(r"^## Connected mode\n(.*?)(?=^## |\Z)", re.M | re.S)
TOOL_RE = re.compile(r"`([a-z][a-z0-9_]*)`")
# A record is an object literal or a call to a builder such as namedScrapeCreators().
RECORD_RE = re.compile(r"^  ([a-z][a-z0-9_]*): (?:\{|([A-Za-z]\w*)\()", re.M)
BUILDER_RE = re.compile(r"^function (\w+)\(.*?^\}", re.M | re.S)
PRICE_RE = re.compile(r"price:\s*\{[^}]*mode:\s*'(\w+)'", re.S)
MARK_OK = {"free", "paid, uses credits"}
OPENER = (
    "If the Single Brain MCP is connected (a `search_tools` tool exists), "
    "use the tools below instead of asking for keys."
)


def section_of(text):
    match = SECTION_RE.search(text)
    return match.group(1) if match else None


def rows_in(section):
    """Return (tool id, mark) pairs from the Gateway tool column."""
    found = []
    seen = set()
    for line in section.splitlines():
        if not line.startswith("|"):
            continue
        if re.match(r"^\|\s*---", line) or re.match(r"^\|\s*Step\s*\|", line):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        mark = cells[-1]
        if mark not in MARK_OK:
            raise SystemExit(f"bad mark {mark!r} on row: {line}")
        for tool_id in TOOL_RE.findall(cells[1]):
            pair = (tool_id, mark)
            if pair not in seen:
                seen.add(pair)
                found.append(pair)
    return found


def mark_for(mode):
    if mode == "free":
        return "free"
    if mode in ("flat", "vendor_markup"):
        return "paid, uses credits"
    return None


def catalog_from(text):
    records = list(RECORD_RE.finditer(text))
    builders = {m.group(1): PRICE_RE.search(m.group(0)) for m in BUILDER_RE.finditer(text)}
    catalog = {}
    for index, record in enumerate(records):
        end = records[index + 1].start() if index + 1 < len(records) else len(text)
        builder = record.group(2)
        price = builders.get(builder) if builder else PRICE_RE.search(text[record.end():end])
        catalog[record.group(1)] = price.group(1) if price else None
    return catalog


def fetch_tools_ts():
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
        return path.read_text(encoding="utf-8"), str(path)
    override = os.environ.get("GATEWAY_TOOLS_TS")
    if override:
        path = Path(override)
        return path.read_text(encoding="utf-8"), str(path)
    if not API_PATH:
        raise SystemExit(
            "No Gateway catalog given. Pass a local catalog file path as the first "
            "argument, or set GATEWAY_TOOLS_TS or GATEWAY_TOOLS_API_PATH."
        )
    proc = subprocess.run(
        ["gh", "api", API_PATH, "-H", "Accept: application/vnd.github.raw"],
        capture_output=True,
        text=True,
    )
    if proc.returncode == 0 and "mode:" in proc.stdout:
        return proc.stdout, "gh api " + API_PATH
    detail = (proc.stderr or proc.stdout or "no response").strip().splitlines()
    tail = detail[-1] if detail else "no response"
    raise SystemExit(
        "Could not read the Gateway catalog file "
        f"({tail}). Pass a local catalog file path as the first argument."
    )


def main():
    root = Path(__file__).resolve().parents[1]
    per_skill = {}
    problems = []
    for slug in ROOT_GLOBS:
        path = root / slug / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        section = section_of(text)
        if section is None:
            problems.append(f"{slug}: missing Connected mode section")
            continue
        if OPENER not in section:
            problems.append(f"{slug}: missing the search_tools opener")
        if "onboarding_next_step" in section:
            problems.append(f"{slug}: names onboarding_next_step")
        if re.search(r"via:\s*[\"']skill[\"']", section):
            problems.append(f"{slug}: calls onboarding via skill")
        if "$" in section or re.search(r"\b(balance|grant)\b", section):
            problems.append(f"{slug}: price, balance, or grant text")
        if "credits" in section.replace("paid, uses credits", ""):
            problems.append(f"{slug}: credit wording outside the paid mark")
        if "llm_chat" in section and slug != "sales-playbook":
            problems.append(f"{slug}: names llm_chat")
        per_skill[slug] = rows_in(section)
        if not per_skill[slug]:
            problems.append(f"{slug}: no tool ids in the table")

    try:
        tools_text, source = fetch_tools_ts()
    except SystemExit as exc:
        print(exc)
        return 1
    catalog = catalog_from(tools_text)
    if "list_gsc_sites" not in catalog:
        print(f"catalog from {source} has no tool records")
        return 1

    mismatches = []
    for slug in ROOT_GLOBS:
        for tool_id, mark in per_skill.get(slug, []):
            mode = catalog.get(tool_id)
            if mode is None:
                mismatches.append(f"{slug}: {tool_id} is missing from tools.ts")
                continue
            expected = mark_for(mode)
            if expected is None:
                mismatches.append(f"{slug}: {tool_id} has price.mode {mode!r}")
            elif mark != expected:
                mismatches.append(
                    f"{slug}: {tool_id} is marked {mark!r} but price.mode is {mode!r} ({expected})"
                )

    distinct = []
    for slug in ROOT_GLOBS:
        for tool_id, _mark in per_skill.get(slug, []):
            if tool_id not in distinct:
                distinct.append(tool_id)

    print(f"catalog: {source}")
    print(f"tools.ts records: {len(catalog)}")
    print(f"skills: {len(per_skill)}")
    print(f"distinct tool ids: {len(distinct)}")
    print()
    for slug in ROOT_GLOBS:
        rendered = ", ".join(f"{tool_id}={mark}" for tool_id, mark in per_skill.get(slug, []))
        print(f"{slug} ({len(per_skill.get(slug, []))}): {rendered}")
    print()
    if mismatches:
        print(f"mismatches ({len(mismatches)}):")
        for item in mismatches:
            print(f"  {item}")
    else:
        print(f"ok: {len(distinct)} tool ids match tools.ts id and price.mode")
    if problems:
        print()
        print("section problems:")
        for problem in problems:
            print(f"  {problem}")
    if mismatches or problems:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
