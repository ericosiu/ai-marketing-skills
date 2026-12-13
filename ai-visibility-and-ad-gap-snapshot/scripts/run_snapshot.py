#!/usr/bin/env python3
"""AI visibility + ad-gap snapshot, bring-your-own-keys version. Stdlib only.

5 buyer prompts on ChatGPT (OpenAI API, web search) and Perplexity (Sonar API) -> the top 3 competitors those
answers name -> live ad counts for the brand + those 3 from the Meta, Google and LinkedIn ad libraries
(ScrapeCreators API) -> one combined gap score, a 1-page snapshot and a 4-line note draft. It never sends.

  python3 scripts/run_snapshot.py --demo                       # no keys: runs on the bundled Acme Legal fixture
  python3 scripts/run_snapshot.py --input my_answers.json      # no keys: you pasted answers + ad counts
  python3 scripts/run_snapshot.py --company "Acme Legal" --domain acmelegal.example \
      --category "commercial litigation law firm" --market "the UK"   # live, needs keys in .env

Keys (see .env.example): OPENAI_API_KEY, PERPLEXITY_API_KEY, SCRAPECREATORS_API_KEY. Missing keys never crash;
the step is skipped and the snapshot says "unverified".
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import snapshot_core as core  # noqa: E402
import crm_hook  # noqa: E402

OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-5-mini")
PERPLEXITY_MODEL = os.environ.get("PERPLEXITY_MODEL", "sonar")
AD_BASE = os.environ.get("AD_LIBRARY_BASE_URL", "https://api.scrapecreators.com")
GOOGLE_MAX_PAGES = 5


def load_env(path: Path) -> None:
    """Read KEY=value lines from .env without overriding real environment variables."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"'))


def _http(method: str, url: str, headers: dict[str, str], body: Any = None, timeout: int = 90) -> Optional[dict]:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode() or "{}")
    except Exception as exc:  # noqa: BLE001
        print("  lookup failed: " + url.split("?")[0] + " (" + type(exc).__name__ + ")", file=sys.stderr)
        return None


def ask_chatgpt(prompt: str) -> tuple[str, list[dict[str, Any]]]:
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        return "", []
    d = _http("POST", "https://api.openai.com/v1/responses", {"Authorization": "Bearer " + key},
              {"model": OPENAI_MODEL, "tools": [{"type": "web_search"}], "input": prompt})
    text, srcs = "", []
    for item in (d or {}).get("output") or []:
        for c in item.get("content") or []:
            if c.get("type") == "output_text":
                text += c.get("text") or ""
                for a in c.get("annotations") or []:
                    if a.get("url"):
                        srcs.append({"url": a["url"], "label": a.get("title")})
    return text, srcs


def ask_perplexity(prompt: str) -> tuple[str, list[dict[str, Any]]]:
    key = os.environ.get("PERPLEXITY_API_KEY")
    if not key:
        return "", []
    d = _http("POST", "https://api.perplexity.ai/chat/completions", {"Authorization": "Bearer " + key},
              {"model": PERPLEXITY_MODEL, "messages": [{"role": "user", "content": prompt}]}) or {}
    text = ((d.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
    srcs = [{"url": r.get("url"), "label": r.get("title")} for r in d.get("search_results") or [] if r.get("url")]
    if not srcs:
        srcs = [{"url": u, "label": ""} for u in d.get("citations") or [] if isinstance(u, str)]
    return text, srcs


def ai_pass(company: str, domain: str, category: str, market: str) -> list[dict[str, Any]]:
    answers = []
    for p in core.buyer_prompts(company, domain, category, market):
        for eng, fn in (("chatgpt", ask_chatgpt), ("perplexity", ask_perplexity)):
            text, srcs = fn(p["prompt"])
            answers.append({"engine": eng, "prompt_id": p["id"], "kind": p["kind"], "prompt": p["prompt"],
                            "ok": bool(text), "text": text[:4000], "sources": srcs[:30]})
    return answers


def _ads(path: str, params: dict[str, str]) -> Optional[dict]:
    key = os.environ.get("SCRAPECREATORS_API_KEY")
    if not key:
        return None
    return _http("GET", AD_BASE + path + "?" + urllib.parse.urlencode(params), {"x-api-key": key})


def ad_counts_for(name: str, domain: str) -> dict[str, Optional[int]]:
    dom = core.root_domain(domain)
    meta = _ads("/v1/facebook/adLibrary/company/ads", {"companyName": name, "status": "ACTIVE", "trim": "true"})
    m = len(core.meta_rows_for(meta.get("results") or [], name, dom)) if isinstance(meta, dict) else None
    ads: list[dict[str, Any]] = []
    ok, cursor = False, None
    for _ in range(GOOGLE_MAX_PAGES):
        q = {"domain": dom, "region": "US"}
        if cursor:
            q["cursor"] = urllib.parse.unquote(str(cursor))
        res = _ads("/v1/google/company/ads", q)
        if not isinstance(res, dict):
            break
        ok = True
        ads += [a for a in res.get("ads") or [] if isinstance(a, dict)]
        cursor = res.get("cursor")
        if not cursor:
            break
    g = core.google_live_count(ads) if ok else None
    li = _ads("/v1/linkedin/ads/search", {"company": name})
    li_n = core.linkedin_count(li, name)[0] if isinstance(li, dict) else None
    return {"meta": m, "google": g, "linkedin": li_n}


def write_outputs(s: dict[str, Any], answers: list[dict[str, Any]], out: Path, first_name: str) -> None:
    out.mkdir(parents=True, exist_ok=True)
    md = core.render_markdown(s, datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    (out / "snapshot.md").write_text(md)
    (out / "snapshot.html").write_text(core.render_html(md, s["company"] + " snapshot"))
    (out / "results.json").write_text(json.dumps({"answers": answers, "summary": s}, indent=1))
    if s["gate"]["draft"]:
        (out / "note_draft.txt").write_text(core.founder_note(s, first_name or "there") + "\n")
    print(json.dumps({"company": s["company"], "combined_gap_score": s["combined_gap_score"],
                      "ai_visibility_gap": s["ai_visibility_gap"], "ad_volume_gap": s["ad_volume_gap"],
                      "gate": s["gate"], "out": str(out)}, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--company")
    ap.add_argument("--domain")
    ap.add_argument("--category")
    ap.add_argument("--market")
    ap.add_argument("--first-name", default="")
    ap.add_argument("--competitor", action="append", default=[], help="override, up to 3, name=domain")
    ap.add_argument("--stale-exec", action="store_true", help="AI answers show outdated leadership info")
    ap.add_argument("--input", type=Path, help="JSON with company, domain, answers, ad_counts (no keys needed)")
    ap.add_argument("--demo", action="store_true", help="run on the bundled fictional Acme Legal fixture")
    ap.add_argument("--out", type=Path, default=Path("snapshot-output"))
    a = ap.parse_args()
    load_env(HERE.parent / ".env")

    if a.demo or a.input:
        src = a.input or (HERE.parent / "tests" / "fixtures" / "sample_raw.json")
        d = json.loads(Path(src).read_text())
        comps = d.get("competitors") or core.extract_competitors(d["answers"], d["domain"], n=3)
        s = core.assemble(d["company"], d["domain"], d["answers"], comps, d["ad_counts"],
                          crm_clear=not crm_hook.should_skip(d["domain"]), stale_exec=a.stale_exec)
        write_outputs(s, d["answers"], a.out, a.first_name or "Jane")
        return

    if not all([a.company, a.domain, a.category, a.market]):
        ap.error("live mode needs --company, --domain, --category and --market (or use --demo / --input)")
    if crm_hook.should_skip(a.domain):
        print("Skipped: crm_hook.should_skip() says this domain is already a customer, open deal or do-not-contact.")
        return
    missing = [k for k in ("OPENAI_API_KEY", "PERPLEXITY_API_KEY", "SCRAPECREATORS_API_KEY") if not os.environ.get(k)]
    if missing:
        print("Note: missing " + ", ".join(missing) + ". Those steps are skipped and shown as unverified. "
              "Copy .env.example to .env, or connect the Single Brain Gateway to run with no keys.", file=sys.stderr)
    answers = ai_pass(a.company, a.domain, a.category, a.market)
    comps = []
    for c in a.competitor[:3]:
        name, _, dom = c.partition("=")
        comps.append({"name": name.strip(), "domain": core.root_domain(dom)})
    comps = comps or core.extract_competitors(answers, a.domain, n=3)
    counts = {core.root_domain(a.domain): ad_counts_for(a.company, a.domain)}
    for c in comps:
        counts[c["domain"]] = ad_counts_for(c["name"], c["domain"])
    s = core.assemble(a.company, core.root_domain(a.domain), answers, comps, counts, crm_clear=True,
                      stale_exec=a.stale_exec)
    write_outputs(s, answers, a.out, a.first_name)


if __name__ == "__main__":
    main()
