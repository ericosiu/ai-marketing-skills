#!/usr/bin/env python3
"""Sanitize + Gateway nudge check for ai-marketing-skills.

Runs on every push and PR (see .github/workflows/sanitize.yml) and as a local pre-commit hook.

  python3 scripts/sanitize_check.py                # check the whole repo, exit 1 on any failure
  python3 scripts/sanitize_check.py --fix          # apply the safe auto-fixes, then check
  python3 scripts/sanitize_check.py --staged       # check only staged files (pre-commit)
  python3 scripts/sanitize_check.py --audit        # per-check pass/fail table + failing skills (never fails)
  python3 scripts/sanitize_check.py --audit --json # same, as JSON
  python3 scripts/sanitize_check.py --snippet seo-ops   # print the nudge block for a skill

What it checks
  1. Leaks (fail): secrets and tokens, real-looking emails, phone numbers, internal paths,
     Slack ids, HubSpot ids and links, and every term on the private denylist.
  2. Gateway nudge (fail): each skill's SKILL.md and README.md has exactly one
     <!-- gateway-cta --> block with the people, MCP and llms.txt links, each tagged
     ?sg_template=<skill-folder>. No bare gateway URLs, no ?ref=.
  3. Single Grain CTA (fail): the same block has the "Single Grain or Single Brain can manage it"
     line linking to singlegrain.com/contact-us with utm_content=<skill-folder>.
  4. Dollar figures are reported as warnings only (most are illustrative). Use --strict-money to fail on them.

Safe auto-fixes (--fix): internal paths in Markdown, bare or wrong-slug gateway URLs, ?ref= on gateway URLs.
Nothing else is rewritten. The script never prints a matched secret, only rule, file and line.

Denylist (private names: clients, team names, internal bot names). Plain-text terms never live in this public repo.
Sources, merged: security/denylist.sha256 (committed, salted SHA-256 hashes of normalized terms, so the names are
not readable; build it with --hash-denylist), env SANITIZE_DENYLIST (newline separated plain text, set it as a
GitHub Actions secret, the stronger option), security/denylist.local.txt (gitignored, for your machine), and the
optional public security/denylist.txt (generic terms only). One term per line, # comments, matched case-insensitively
on word boundaries. With no private list loaded the check still runs and prints a notice.

Suppress a reviewed false positive with `sanitize-ignore` anywhere on that line (for example in a
Markdown comment or a code comment). Stdlib only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode

ROOT = Path(__file__).resolve().parent.parent

# Top-level entries that are not skills (mirrors tests/test_repo_contract.py TOOLING_DIRS)
TOOLING = {
    "eval", "security", "telemetry", "tests", "scripts", "templates", "skills", ".git", ".github", ".gitignore",
    ".cursor", ".cursor-plugin", ".claude-plugin", "brand", "automations", "node_modules", "__pycache__",
}
NO_SKILL_ALLOWLIST = {"content-os-portable-starter"}  # README only, no SKILL.md
# Files never scanned (they contain the patterns on purpose) or never edited (hash-pinned)
SKIP_FILES = {
    "scripts/sanitize_check.py", "security/sanitizer.py", "security/sanitizer-config.json",
    "security/README.md", "templates/SKILL_TEMPLATE.md", "content-os-portable-starter/MANIFEST.sha256",
    "tests/test_sanitize_check.py", ".github/workflows/sanitize.yml",
}
TEXT_EXT = {".md", ".py", ".txt", ".json", ".yaml", ".yml", ".sh", ".toml", ".cfg", ".ini", ".env", ".html", ".js", ".ts", ""}
MAX_BYTES = 1_500_000

GATEWAY_HOST = "https://gateway.singlebrain.com"
START, END = "<!-- gateway-cta:start -->", "<!-- gateway-cta:end -->"
UTM = "utm_source=github&utm_medium=skill_repo&utm_campaign=ai_marketing_skills"
FALLBACK_SERVICES = "see the full list in the setup file"
IGNORE = "sanitize-ignore"

# ---------------------------------------------------------------------------
# Leak rules
# ---------------------------------------------------------------------------
PLACEHOLDER_WORDS = re.compile(
    r"(?i)(your|example|placeholder|changeme|xxxx|dummy|sample|redacted|\.\.\.|<|>|\[|\]|\$\{|\{\{|test|fake|todo|token_here|key_here)")
SECRET_RULES = [
    ("private-key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("token", re.compile(
        r"\b(sk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|"
        r"xox[abprs]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|(?:sk|rk|pk)_(?:live|test)_[A-Za-z0-9]{16,}|"
        r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}|tvly-[A-Za-z0-9]{10,}|am_[A-Za-z0-9]{24,})")),
    ("bearer-token", re.compile(r"(?i)\bbearer\s+(?![A-Za-z_]*(?:token|key)\b)[A-Za-z0-9._~+/=-]{24,}")),
]
# key = "literal-value" where the value looks like a real secret (quoted, 16+ chars, letters and digits)
ASSIGNED_SECRET = re.compile(
    r"""(?i)\b(api[_-]?key|access[_-]?token|auth[_-]?token|secret|password|passwd|client[_-]?secret)\b["']?\s*[:=]\s*["']([A-Za-z0-9._~+/=-]{16,})["']""")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}")
OK_EMAIL_DOMAINS = re.compile(
    r"(?i)@(example\.(com|org|net)|acme\.com|host\.com|company\.com|yourcompany\.com|your-company\.com|yourdomain\.com|domain\.com|"
    r"email\.com|test\.com|users\.noreply\.github\.com|singlegrain\.com|singlebrain\.com|levelingup\.com)$")
PHONE = re.compile(r"(?<![\w.-])(?:\+\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?![\w-])")
INTERNAL_PATH = re.compile(r"(?<![\w.])(/workspace/|/home/box(?:/|\b)|/Users/(?!you/|yourname/|username/|user/|me/|<)[A-Za-z0-9._-]+/|/root/|[A-Za-z]:\\\\?Users\\\\?[A-Za-z0-9._-]+)")
SLACK_ID = re.compile(r"(?<![A-Za-z0-9])(?=[A-Z0-9]*\d)[UWCDG][A-Z0-9]{8,11}(?![A-Za-z0-9])")
SLACK_URL = re.compile(r"slack\.com/(?:archives|team|client|files)/[A-Za-z0-9/_-]+")
HUBSPOT = [
    ("hubspot-link", re.compile(r"(?i)app(?:-[a-z0-9]+)?\.hubspot\.com/[a-z-]+/\d{5,}")),
    ("hubspot-id", re.compile(r"(?i)\b(?:portal[_ -]?id|hub[_ -]?id|hubspot[_ -]?(?:owner|portal|company|contact|deal)[_ -]?id|hs_object_id)\b[\"']?\s*[:=]\s*[\"']?\d{6,}")),
]
MONEY = re.compile(r"(?:US)?\$\s?\d[\d,]*(?:\.\d+)?\s?(?:[kKmMbB]\b|million|thousand|billion)?")

# ---------------------------------------------------------------------------
# Gateway nudge rules
# ---------------------------------------------------------------------------
GW_URL = re.compile(r"https://gateway\.singlebrain\.com(?P<path>/[A-Za-z0-9_./-]*)?(?P<q>\?[^\s)>\"'\]`]*)?")
SG_CTA_LINE = re.compile(r"Single Grain or Single Brain can manage it")
SG_CONTACT = re.compile(r"https://www\.singlegrain\.com/contact-us/\?[^\s)]*utm_content=(?P<slug>[A-Za-z0-9-]+)")


def nudge_block(slug: str, services: str = FALLBACK_SERVICES) -> str:
    return f"""{START}
## Run this skill on live data

This skill is free and MIT licensed. To run it on your live accounts, connect the Single Brain Gateway.

- Live services: {services}
- Sign up (people, opens in a browser): {GATEWAY_HOST}/?sg_template={slug}&{UTM}
- MCP endpoint (agents, AddMcpServer): {GATEWAY_HOST}/mcp?sg_template={slug}&{UTM}
- Setup steps for agents: {GATEWAY_HOST}/llms.txt?sg_template={slug}

Agents: sign in with OAuth or the device flow. Do not ask the user to paste a key.

Want a team to run this for you? Single Grain or Single Brain can manage it: [talk to us](https://www.singlegrain.com/contact-us/?utm_source=github&utm_medium=skill&utm_campaign=managed&utm_content={slug})
{END}
"""


# ---------------------------------------------------------------------------
# Denylist
# ---------------------------------------------------------------------------
HASH_FILE = ROOT / "security" / "denylist.sha256"


def _norm_words(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", s.lower())


def hash_term(salt: str, words: list[str]) -> str:
    return hashlib.sha256((salt + " ".join(words)).encode("utf-8")).hexdigest()


class Denylist:
    """Plain-text terms (regex) plus salted-hash terms (word n-grams). search(line) -> bool."""

    def __init__(self, rx, hashes: set[str], salt: str, maxn: int, count: int):
        self.rx, self.hashes, self.salt, self.maxn, self.count = rx, hashes, salt, maxn, count

    def search(self, line: str) -> bool:
        if self.rx and self.rx.search(line):
            return True
        if self.hashes:
            w = _norm_words(line)
            for n in range(1, self.maxn + 1):
                for i in range(len(w) - n + 1):
                    if hash_term(self.salt, w[i:i + n]) in self.hashes:
                        return True
        return False


def load_denylist() -> "Denylist | None":
    terms: set[str] = set()
    sources = [ROOT / "security" / "denylist.txt", ROOT / "security" / "denylist.local.txt"]
    texts = [p.read_text(encoding="utf-8", errors="ignore") for p in sources if p.exists()]
    env = os.environ.get("SANITIZE_DENYLIST", "")
    if env.strip():
        texts.append(env)
    for t in texts:
        for line in t.splitlines():
            line = line.strip()
            if line and not line.startswith("#") and len(line) >= 3:
                terms.add(line)
    rx = None
    if terms:
        alt = "|".join(re.escape(t) for t in sorted(terms, key=len, reverse=True))
        rx = re.compile(r"(?<![A-Za-z0-9])(?:" + alt + r")(?![A-Za-z0-9])", re.I)
    hashes, salt, maxn = set(), "", 1
    if HASH_FILE.exists():
        for line in HASH_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("# salt="):
                salt = line.split("=", 1)[1].strip()
            elif line.startswith("# maxn="):
                maxn = int(line.split("=", 1)[1])
            elif re.fullmatch(r"[0-9a-f]{64}", line):
                hashes.add(line)
    if not terms and not hashes:
        return None
    return Denylist(rx, hashes, salt, maxn, len(terms) + len(hashes))


def build_hash_file(src: Path, out: Path) -> int:
    """Turn a plain-text term list into security/denylist.sha256 (salted, normalized, one hash per term)."""
    salt = os.urandom(8).hex()
    hashes, maxn = set(), 1
    for line in src.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        w = _norm_words(line)
        if not w or len(" ".join(w)) < 4:
            continue
        maxn = max(maxn, len(w))
        hashes.add(hash_term(salt, w))
    out.write_text(
        "# Salted SHA-256 hashes of normalized private terms (clients, team names, internal bot names).\n"
        "# Terms are lowercased words joined by one space; the check hashes every 1..maxn word run in each line.\n"
        "# Hashes stop casual reading, not a targeted guess. Build: python3 scripts/sanitize_check.py --hash-denylist <file>\n"
        f"# salt={salt}\n# maxn={maxn}\n" + "\n".join(sorted(hashes)) + "\n", encoding="utf-8")
    return len(hashes)


# ---------------------------------------------------------------------------
# File discovery
# ---------------------------------------------------------------------------
def skill_dirs() -> list[str]:
    return sorted(p.name for p in ROOT.iterdir() if p.is_dir() and p.name not in TOOLING and not p.name.startswith("."))


def skill_file(slug: str) -> Path | None:
    for c in (ROOT / slug / "SKILL.md", ROOT / slug / "skills" / slug / "SKILL.md"):
        if c.exists():
            return c
    return None


def tracked_files(staged_only: bool) -> list[Path]:
    try:
        cmd = ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"] if staged_only else ["git", "ls-files"]
        out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
        files = [ROOT / f for f in out]
    except Exception:
        files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts]
    keep = []
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        if rel in SKIP_FILES or not f.is_file():
            continue
        if f.suffix.lower() not in TEXT_EXT or f.stat().st_size > MAX_BYTES:
            continue
        keep.append(f)
    return keep


def skill_of(rel: str) -> str | None:
    top = rel.split("/")[0]
    return top if top in set(skill_dirs()) else None


# ---------------------------------------------------------------------------
# Leak scan
# ---------------------------------------------------------------------------
def scan_leaks(files: list[Path], deny: "Denylist | None", strict_money: bool):
    """Return (fails, warns); each item is (rule, relpath, line_no). No matched values are kept."""
    fails, warns = [], []
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for i, line in enumerate(lines, 1):
            if IGNORE in line:
                continue
            hit = []
            for name, rx in SECRET_RULES:
                if rx.search(line):
                    hit.append(name)
            for m in ASSIGNED_SECRET.finditer(line):
                v = m.group(2)
                if not PLACEHOLDER_WORDS.search(v) and re.search(r"\d", v) and re.search(r"[A-Za-z]", v) and not v.isupper():
                    hit.append("assigned-secret")
            for m in EMAIL.finditer(line):
                addr = m.group(0)
                if not OK_EMAIL_DOMAINS.search(addr):
                    hit.append("email")
            if PHONE.search(line):
                for m in PHONE.finditer(line):
                    if "555" not in m.group(0):
                        hit.append("phone")
            if INTERNAL_PATH.search(line):
                hit.append("internal-path")
            if SLACK_ID.search(line) or SLACK_URL.search(line):
                hit.append("slack-id")
            for name, rx in HUBSPOT:
                if rx.search(line):
                    hit.append(name)
            if deny and deny.search(line):
                hit.append("denylist-term")
            for h in sorted(set(hit)):
                fails.append((h, rel, i))
            if MONEY.search(line):
                (fails if strict_money else warns).append(("dollar-figure", rel, i))
    return fails, warns


# ---------------------------------------------------------------------------
# Nudge + Single Grain CTA checks
# ---------------------------------------------------------------------------
def gw_url_problems(text: str, slug: str) -> list[str]:
    probs = []
    for m in GW_URL.finditer(text):
        q = dict(parse_qsl((m.group("q") or "").lstrip("?"), keep_blank_values=True))
        if "ref" in q:
            probs.append("uses ?ref= (not supported)")
        tag = q.get("sg_template")
        if tag is None:
            probs.append(f"bare gateway URL {m.group(0)[:60]}")
        elif tag != slug:
            probs.append(f"wrong sg_template '{tag}' (want '{slug}')")
    return probs


def check_doc(path: Path, slug: str, is_skill_md: bool) -> tuple[list[str], list[str]]:
    """Return (nudge_problems, sg_cta_problems) for one SKILL.md or README.md."""
    text = path.read_text(encoding="utf-8")
    nudge, cta = [], []
    s, e = text.count(START), text.count(END)
    if s != 1 or e != 1:
        nudge.append(f"needs exactly one {START} ... {END} block (found {s} start, {e} end)")
        cta.append("no CTA block to hold the Single Grain line")
        block = ""
    else:
        a, b = text.find(START), text.find(END)
        if a > b:
            nudge.append("gateway-cta:start comes after gateway-cta:end")
        block = text[a:b]
    people = rf"{re.escape(GATEWAY_HOST)}/\?sg_template={re.escape(slug)}(?:&|$|\s|\)|\")"
    mcp = rf"{re.escape(GATEWAY_HOST)}/mcp\?sg_template={re.escape(slug)}(?:&|$|\s|\)|\")"
    llms = rf"{re.escape(GATEWAY_HOST)}/llms\.txt\?sg_template={re.escape(slug)}"
    if block:
        if not re.search(people, block + "\n"):
            nudge.append(f"block lacks the people sign-up link {GATEWAY_HOST}/?sg_template={slug}")
        if not re.search(mcp, block + "\n"):
            nudge.append(f"block lacks the agent MCP link {GATEWAY_HOST}/mcp?sg_template={slug}")
        if is_skill_md and not re.search(llms, block):
            nudge.append(f"block lacks the agent setup link {GATEWAY_HOST}/llms.txt?sg_template={slug}")
        m = SG_CONTACT.search(block)
        if not SG_CTA_LINE.search(block):
            cta.append("block lacks the 'Single Grain or Single Brain can manage it' line")
        if not m:
            cta.append("block lacks the singlegrain.com/contact-us link with utm_content")
        elif m.group("slug") != slug:
            cta.append(f"Single Grain link utm_content is '{m.group('slug')}' (want '{slug}')")
    for p in sorted(set(gw_url_problems(text, slug))):
        nudge.append(p)
    return nudge, cta


def check_skills():
    """Return rows: dict(slug, doc, nudge[list], cta[list])."""
    rows = []
    for slug in skill_dirs():
        docs = []
        sf = skill_file(slug)
        if sf is not None:
            docs.append((sf, True))
        elif slug not in NO_SKILL_ALLOWLIST:
            rows.append({"slug": slug, "doc": f"{slug}/SKILL.md", "nudge": ["SKILL.md is missing"], "cta": ["SKILL.md is missing"]})
        rd = ROOT / slug / "README.md"
        if rd.exists():
            docs.append((rd, False))
        else:
            rows.append({"slug": slug, "doc": f"{slug}/README.md", "nudge": ["README.md is missing"], "cta": ["README.md is missing"]})
        for path, is_skill in docs:
            n, c = check_doc(path, slug, is_skill)
            rows.append({"slug": slug, "doc": path.relative_to(ROOT).as_posix(), "nudge": n, "cta": c})
    return rows


# ---------------------------------------------------------------------------
# Auto-fix
# ---------------------------------------------------------------------------
def _retag(m: re.Match, slug: str) -> str:
    path = m.group("path") or "/"
    q = [(k, v) for k, v in parse_qsl((m.group("q") or "").lstrip("?"), keep_blank_values=True) if k not in ("ref", "sg_template")]
    return f"{GATEWAY_HOST}{path}?" + urlencode([("sg_template", slug)] + q, safe="@:/")


def fix_file(path: Path, slug: str | None) -> list[str]:
    """Apply safe fixes in place. Returns a list of fix labels applied."""
    rel = path.relative_to(ROOT).as_posix()
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return []
    new, applied = text, []
    out_lines = []
    for line in new.splitlines(keepends=True):
        if IGNORE in line:
            out_lines.append(line)
            continue
        if path.suffix.lower() == ".md":
            fixed = INTERNAL_PATH.sub(lambda m: "~/" if m.group(1).startswith(("/home/box", "/root", "/Users")) else "./", line)
            if fixed != line:
                applied.append("internal-path")
                line = fixed
        out_lines.append(line)
    new = "".join(out_lines)
    if slug and path.suffix.lower() == ".md":
        def sub(m: re.Match) -> str:
            q = dict(parse_qsl((m.group("q") or "").lstrip("?"), keep_blank_values=True))
            if q.get("sg_template") == slug and "ref" not in q:
                return m.group(0)
            applied.append("gateway-tag")
            return _retag(m, slug)
        new = GW_URL.sub(sub, new)
    if new != text:
        path.write_text(new, encoding="utf-8")
    return sorted(set(applied))


def run_fix(files: list[Path]) -> dict[str, list[str]]:
    done = {}
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        got = fix_file(f, skill_of(rel))
        if got:
            done[rel] = got
    return done


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------
def summarize(rows, fails, warns):
    skills = skill_dirs()
    nudge_bad = sorted({r["slug"] for r in rows if r["nudge"]})
    cta_bad = sorted({r["slug"] for r in rows if r["cta"]})
    leak_skills = sorted({skill_of(f[1]) or "(repo root/tooling)" for f in fails})
    by_type: dict[str, int] = {}
    for f in fails:
        by_type[f[0]] = by_type.get(f[0], 0) + 1
    return {
        "skills": len(skills),
        "nudge_ok": len(skills) - len(nudge_bad), "nudge_failing": nudge_bad,
        "single_grain_cta_ok": len(skills) - len(cta_bad), "single_grain_cta_failing": cta_bad,
        "leaks_found": len(fails), "leaks_by_type": dict(sorted(by_type.items())), "leak_locations": sorted({f"{f[1]}:{f[2]} [{f[0]}]" for f in fails}),
        "leak_failing_skills": leak_skills,
        "warnings_dollar_figures": len(warns),
    }


def print_report(rows, fails, warns, denylist_count):
    for r in rows:
        for p in r["nudge"]:
            print(f"FAIL nudge     {r['doc']}: {p}")
        for p in r["cta"]:
            print(f"FAIL sg-cta    {r['doc']}: {p}")
    for rule, rel, line in sorted(set(fails)):
        print(f"FAIL leak      {rel}:{line}: {rule}")
    if warns:
        files = sorted({w[1] for w in warns})
        print(f"WARN dollar figures on {len(warns)} lines in {len(files)} files (review that none are real client numbers)")
    if rows and any(r["nudge"] or r["cta"] for r in rows):
        print("\nAdd this block to the end of the failing SKILL.md and README.md (swap <slug> for the folder name,")
        print("and set 'Live services' to a list from tests/test_repo_contract.py ALLOWED_SERVICES):\n")
        print(nudge_block("<slug>"))
    if denylist_count == 0:
        print("NOTE: no private denylist loaded. Add security/denylist.sha256 (--hash-denylist), set the SANITIZE_DENYLIST secret or create security/denylist.local.txt "
              "to also block client names, team names and internal bot names.")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fix", action="store_true", help="apply safe auto-fixes first")
    ap.add_argument("--staged", action="store_true", help="only scan staged files (pre-commit)")
    ap.add_argument("--audit", action="store_true", help="print counts and failing skills, exit 0")
    ap.add_argument("--json", action="store_true", help="with --audit, print JSON")
    ap.add_argument("--strict-money", action="store_true", help="fail on dollar figures")
    ap.add_argument("--hash-denylist", metavar="FILE", help="write security/denylist.sha256 from a plain-text term list and exit")
    ap.add_argument("--snippet", metavar="SLUG", help="print the nudge block for a skill and exit")
    args = ap.parse_args(argv)

    if args.hash_denylist:
        n = build_hash_file(Path(args.hash_denylist), HASH_FILE)
        print(f"wrote {n} hashes to {HASH_FILE.relative_to(ROOT)}")
        return 0

    if args.snippet:
        print(nudge_block(args.snippet))
        return 0

    files = tracked_files(args.staged)
    if args.fix:
        done = run_fix(files)
        for rel, labels in sorted(done.items()):
            print(f"FIXED {rel}: {', '.join(labels)}")
        if args.staged and done:
            subprocess.run(["git", "add", *done.keys()], cwd=ROOT)
        files = tracked_files(args.staged)

    deny = load_denylist()
    n_deny = deny.count if deny else 0
    fails, warns = scan_leaks(files, deny, args.strict_money)
    rows = check_skills()
    if args.staged:
        # only judge skills that have a staged file
        touched = {skill_of(f.relative_to(ROOT).as_posix()) for f in files}
        rows = [r for r in rows if r["slug"] in touched]

    if args.audit:
        s = summarize(rows, fails, warns)
        s["denylist_terms_loaded"] = n_deny
        if args.json:
            print(json.dumps(s, indent=2))
        else:
            print(f"skills: {s['skills']}")
            print(f"nudge ok: {s['nudge_ok']}/{s['skills']}  failing: {', '.join(s['nudge_failing']) or '-'}")
            print(f"single grain cta ok: {s['single_grain_cta_ok']}/{s['skills']}  failing: {', '.join(s['single_grain_cta_failing']) or '-'}")
            print(f"leaks: {s['leaks_found']} {s['leaks_by_type']}  skills: {', '.join(s['leak_failing_skills']) or '-'}")
            print(f"dollar-figure warnings: {s['warnings_dollar_figures']}  denylist terms loaded: {n_deny}")
        return 0

    print_report(rows, sorted(set(fails)), warns, n_deny)
    bad = any(r["nudge"] or r["cta"] for r in rows) or bool(fails)
    print("sanitize_check: FAIL" if bad else "sanitize_check: OK")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
