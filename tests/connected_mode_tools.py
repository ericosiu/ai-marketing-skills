#!/usr/bin/env python3
"""Check Connected mode tool ids and free/paid marks against Gateway tools.ts.

Reads each SKILL.md "## Connected mode" table and compares every tool id and
its mark to price.mode in
SingleGrain-Team/singlebrain-gateway src/mcp/catalog/tools.ts on master.
`free` must be marked "free". `flat` and `vendor_markup` must be marked
"paid, uses credits". Exits non-zero when an id is missing or a mark disagrees.
Pass a local tools.ts path as the first argument when this environment cannot
read that private file.

The leftover-credits check reads every "## Connected mode" and "## Connected path"
section in each SKILL.md and each README.md. "paid, uses credits" is the only
credits wording those sections may contain.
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
API_PATH = "/repos/SingleGrain-Team/singlebrain-gateway/contents/src/mcp/catalog/tools.ts?ref=master"
SECTION_RE = re.compile(
    r"^## Connected (?:mode|path)\n(.*?)(?=^## |\Z)",
    re.M | re.S,
)
MODE_ONLY_RE = re.compile(r"^## Connected mode\n(.*?)(?=^## |\Z)", re.M | re.S)
TOOL_RE = re.compile(r"`([a-z][a-z0-9_]*)`")
RECORD_RE = re.compile(r"^  ([a-z][a-z0-9_]*): \{", re.M)
PRICE_RE = re.compile(r"price:\s*\{[^}]*mode:\s*'(\w+)'", re.S)
MARK_OK = {"free", "paid, uses credits"}
OPENER = (
    "If the Single Brain MCP is connected (a `search_tools` tool exists), "
    "use the tools below instead of asking for keys."
)


def section_of(text):
    """Connected mode body only. Tool rows and the other section checks use this."""
    match = MODE_ONLY_RE.search(text)
    return match.group(1) if match else None


def leftover_credit_wording(text):
    """True when mode or path text says credits outside the paid mark."""
    blob = "\n".join(match.group(1) for match in SECTION_RE.finditer(text))
    return "credits" in blob.replace("paid, uses credits", "")


BAD_PATH_FIXTURE = """## Connected mode

| Step | Gateway tool | Mark |
| --- | --- | --- |
| Resolve an @handle | `youtube_get_channel` | free |

## Connected path

These tools are free (no credits).

## Prerequisites

Key path.
"""

CLEAN_PATH_FIXTURE = """## Connected mode

| Step | Gateway tool | Mark |
| --- | --- | --- |
| Topic search | `x_search_posts` | paid, uses credits |

## Connected path

These tools are free.
"""


def check_credit_fixture():
    """The old mode-only check missed 'free (no credits)' under ## Connected path."""
    problems = []
    mode_body = MODE_ONLY_RE.search(BAD_PATH_FIXTURE).group(1)
    if "credits" in mode_body.replace("paid, uses credits", ""):
        problems.append("fixture: bad phrase is not isolated to ## Connected path")
    if not leftover_credit_wording(BAD_PATH_FIXTURE):
        problems.append("fixture: missed free (no credits) inside ## Connected path")
    if leftover_credit_wording(CLEAN_PATH_FIXTURE):
        problems.append("fixture: flagged plain free or the paid mark")
    return problems


def readme_credit_problems(root):
    found = []
    for path in sorted(root.rglob("README.md")):
        if ".git" in path.parts:
            continue
        if leftover_credit_wording(path.read_text(encoding="utf-8")):
            found.append(
                f"{path.relative_to(root)}: credit wording outside the paid mark"
            )
    return found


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
    catalog = {}
    for index, record in enumerate(records):
        end = records[index + 1].start() if index + 1 < len(records) else len(text)
        price = PRICE_RE.search(text[record.end():end])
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
        "Could not read Gateway src/mcp/catalog/tools.ts on master "
        f"({tail}). Pass a local tools.ts path as the first argument."
    )


def main():
    root = Path(__file__).resolve().parents[1]
    per_skill = {}
    problems = []
    fixture_problems = check_credit_fixture()
    if fixture_problems:
        print("credit fixture: failed")
        for item in fixture_problems:
            print(f"  {item}")
    else:
        print("credit fixture: ok")
    problems.extend(fixture_problems)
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
        if leftover_credit_wording(text):
            problems.append(f"{slug}: credit wording outside the paid mark")
        if "llm_chat" in section and slug != "sales-playbook":
            problems.append(f"{slug}: names llm_chat")
        per_skill[slug] = rows_in(section)
        if not per_skill[slug]:
            problems.append(f"{slug}: no tool ids in the table")

    readme_problems = readme_credit_problems(root)
    problems.extend(readme_problems)
    print("readmes: included")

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
