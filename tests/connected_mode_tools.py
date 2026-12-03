#!/usr/bin/env python3
"""Diff Connected mode tool ids against the public Gateway catalog.

Reads each SKILL.md "## Connected mode" table, collects backtick tool ids,
and checks them against https://gateway.singlebrain.com/llms-full.txt
(public GET, no auth). Prints a report. Does not change Eric's contract tests.
"""

import re
import sys
import urllib.request

CATALOG_URL = "https://gateway.singlebrain.com/llms-full.txt"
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

SECTION_RE = re.compile(r"^## Connected mode\n(.*?)(?=^## |\Z)", re.M | re.S)
TOOL_RE = re.compile(r"`([a-z][a-z0-9_]*)`")
MARK_OK = {"free", "paid, uses credits"}
OPENER = (
    "If the Single Brain MCP is connected (a `search_tools` tool exists), "
    "use the tools below instead of asking for keys."
)


def section_of(text):
    match = SECTION_RE.search(text)
    return match.group(1) if match else None


def tools_in(section):
    found = []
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
            if tool_id not in found:
                found.append(tool_id)
    return found


def main():
    from pathlib import Path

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
        per_skill[slug] = tools_in(section)
        if not per_skill[slug]:
            problems.append(f"{slug}: no tool ids in the table")

    request = urllib.request.Request(CATALOG_URL, headers={"User-Agent": "connected-mode-tools"})
    with urllib.request.urlopen(request, timeout=30) as response:
        catalog = response.read().decode("utf-8", errors="replace")

    all_ids = []
    for slug in ROOT_GLOBS:
        for tool_id in per_skill.get(slug, []):
            if tool_id not in all_ids:
                all_ids.append(tool_id)

    missing = [tool_id for tool_id in all_ids if not re.search(rf"\b{re.escape(tool_id)}\b", catalog)]
    present = [tool_id for tool_id in all_ids if tool_id not in missing]

    print(f"catalog: {CATALOG_URL}")
    print(f"skills: {len(per_skill)}")
    print(f"distinct tool ids: {len(all_ids)}")
    print()
    for slug in ROOT_GLOBS:
        ids = per_skill.get(slug, [])
        print(f"{slug} ({len(ids)}): {', '.join(ids)}")
    print()
    print(f"found in llms-full.txt ({len(present)}):")
    for tool_id in present:
        print(f"  {tool_id}")
    print()
    print(f"not found in llms-full.txt ({len(missing)}):")
    for tool_id in missing:
        print(f"  {tool_id}")
    print()
    print(
        "note: the public file names a few write-tool ids in prose and does not "
        "list read-tool ids. A miss means the id is not named in that file."
    )
    if problems:
        print()
        print("section problems:")
        for problem in problems:
            print(f"  {problem}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
