#!/usr/bin/env python3
"""Core logic for the AI visibility + ad-gap snapshot. Stdlib only, no network.

Pure functions: buyer prompts, answer parsing, top-3 competitor extraction from AI answers,
ad-library matching and counting, the gap scores, the draft gate, and the 1-page renderers.
The fetchers (which call the AI engines and the ad libraries) live in run_snapshot.py.
"""
from __future__ import annotations

import html
import re
from collections import Counter
from datetime import datetime, timezone
from typing import Any, Optional
from urllib.parse import urlparse

METHOD_NOTE = ("AI answers vary run to run; this is one live run per engine per prompt, "
               "not a tracked average.")

# Domains that show up as citations but are never a competitor.
NOT_COMPETITORS = {
    "wikipedia.org", "reddit.com", "youtube.com", "linkedin.com", "facebook.com", "instagram.com",
    "x.com", "twitter.com", "medium.com", "quora.com", "forbes.com", "g2.com", "capterra.com",
    "clutch.co", "trustpilot.com", "glassdoor.com", "indeed.com", "crunchbase.com", "bloomberg.com",
    "nytimes.com", "wsj.com", "ft.com", "reuters.com", "businessinsider.com", "techcrunch.com",
    "chambers.com", "legal500.com", "upcity.com", "designrush.com", "goodfirms.co", "yelp.com",
    "google.com", "apple.com", "amazon.com", "github.com", "substack.com", "hubspot.com",
    "gartner.com", "statista.com", "prnewswire.com", "businesswire.com", "yahoo.com", "bbc.co.uk",
}
_CORP = {"inc", "llc", "ltd", "limited", "llp", "plc", "co", "corp", "corporation", "company", "group",
         "the", "gmbh", "sa", "ag", "pc", "pllc", "lp"}


def norm(s: str) -> str:
    """Lowercase alphanumerics only, corporate suffixes dropped: 'Acme Legal, LLP' -> 'acmelegal'."""
    words = [w for w in re.split(r"[^a-z0-9]+", str(s or "").lower()) if w and w not in _CORP]
    return "".join(words)


def root_domain(url_or_domain: str) -> str:
    """'https://www.blog.acme.co.uk/x' -> 'acme.co.uk'; 'acme.com' -> 'acme.com'."""
    s = str(url_or_domain or "").strip().lower()
    host = urlparse(s if "//" in s else "//" + s).hostname or ""
    parts = [p for p in host.split(".") if p]
    if len(parts) >= 3 and parts[-2] in {"co", "com", "org", "net", "ac", "gov"} and len(parts[-1]) == 2:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def buyer_prompts(company: str, domain: str, category: str, market: str) -> list[dict[str, str]]:
    """The 5-prompt buyer rubric. Prompts 1-4 are unbranded (does the AI put the brand on the shortlist?).
    Prompt 5 is branded (what does the AI say about the brand, who does it cite, is the info current?)."""
    return [
        {"id": "p1_best", "kind": "unbranded",
         "prompt": f"What are the best {category} providers in {market}? Give a shortlist with one line on each."},
        {"id": "p2_hire", "kind": "unbranded",
         "prompt": f"I need to hire a {category} firm in {market}. Who should I talk to first, and why?"},
        {"id": "p3_compare", "kind": "unbranded",
         "prompt": f"Compare the top 5 {category} options in {market} on strengths, price level and who each is best for."},
        {"id": "p4_problem", "kind": "unbranded",
         "prompt": f"Which {category} companies in {market} are known for the strongest results? Cite sources."},
        {"id": "p5_brand", "kind": "branded",
         "prompt": f"What do you know about {company} ({domain}) for {category}? Who leads it, and what are the top alternatives?"},
    ]


def mentions(text: str, company: str, domain: str) -> bool:
    t = norm(text)
    keys = {norm(company), norm(root_domain(domain).split(".")[0])}
    return any(k and len(k) >= 3 and k in t for k in keys)


def citation_domains(sources: list[dict[str, Any]]) -> list[str]:
    return [root_domain(s.get("url") or "") for s in sources or [] if s.get("url")]


def extract_competitors(answers: list[dict[str, Any]], prospect_domain: str, n: int = 3,
                        extra_exclude: Optional[set[str]] = None) -> list[dict[str, Any]]:
    """Top n competitors the AI answers actually name.

    Each candidate is a cited domain that is not the prospect and not a directory, publisher or platform.
    Score = number of answers that cite the domain + number of answers whose text names its brand root.
    Ties break by total citation count, then alphabetically, so the pick is deterministic.
    The agent running the skill reviews the list and may override it (competitor_override)."""
    own = root_domain(prospect_domain)
    excl = NOT_COMPETITORS | (extra_exclude or set())
    cited_in: Counter = Counter()
    total: Counter = Counter()
    labels: dict[str, str] = {}
    for a in answers:
        seen = set()
        for s in a.get("sources") or []:
            d = root_domain(s.get("url") or "")
            if not d or d == own or d in excl or "." not in d:
                continue
            total[d] += 1
            labels.setdefault(d, (s.get("label") or "").strip())
            if d not in seen:
                cited_in[d] += 1
                seen.add(d)
    named_in: Counter = Counter()
    for d in total:
        stem = norm(d.split(".")[0])
        if len(stem) < 3:
            continue
        named_in[d] = sum(1 for a in answers if stem in norm(a.get("text") or ""))
    ranked = sorted(total, key=lambda d: (-(cited_in[d] + named_in[d]), -total[d], d))
    out = []
    for d in ranked[:n]:
        out.append({"domain": d, "name": _brand_name(d, labels.get(d, "")),
                    "answers_citing": cited_in[d], "answers_naming": named_in[d], "citations": total[d]})
    return out


def _brand_name(domain: str, label: str) -> str:
    stem = domain.split(".")[0]
    if label and norm(stem) and norm(stem) in norm(label):
        head = re.split(r"\s[|\-:]\s", label)[0].strip()
        if 0 < len(head) <= 40:
            return head
    return stem.replace("-", " ").title()


def visibility_metrics(answers: list[dict[str, Any]], company: str, domain: str,
                       competitors: list[dict[str, Any]]) -> dict[str, Any]:
    """Counts used by the AI visibility gap. answers: [{engine, prompt_id, kind, ok, text, sources}]."""
    ok = [a for a in answers if a.get("ok")]
    own = root_domain(domain)
    present = [a for a in ok if mentions(a.get("text") or "", company, domain)
               or own in citation_domains(a.get("sources") or [])]
    all_cites = [d for a in ok for d in citation_domains(a.get("sources") or [])]
    own_cites = sum(1 for d in all_cites if d == own)
    comp_slot = 0
    comp_named: dict[str, int] = {}
    for c in competitors:
        stem = norm(c["domain"].split(".")[0])
        comp_named[c["name"]] = sum(1 for a in ok if stem and stem in norm(a.get("text") or "")
                                    or c["domain"] in citation_domains(a.get("sources") or []))
    for a in ok:
        if a in present:
            continue
        if any(norm(c["domain"].split(".")[0]) in norm(a.get("text") or "") for c in competitors):
            comp_slot += 1
    unbranded_ok = [a for a in ok if a.get("kind") == "unbranded"]
    unbranded_missing = sum(1 for a in unbranded_ok if a not in present)
    return {
        "ai_calls_ok": len(ok), "ai_calls_total": len(answers),
        "answers_with_brand": len(present), "missing_answers": len(ok) - len(present),
        "unbranded_missing": unbranded_missing,
        "unbranded_prompts_missing": len({a.get("prompt_id") for a in unbranded_ok if a not in present}),
        "citations_total": len(all_cites), "own_citations": own_cites,
        "own_citation_share": round(own_cites / len(all_cites), 4) if all_cites else 0.0,
        "competitor_took_slot_answers": comp_slot, "competitor_named_in": comp_named,
    }


def ai_visibility_gap(missing_answers: int, own_citation_share: float, stale_or_comp_slot: bool,
                      total_answers: int = 10) -> float:
    """0-100. 60 pts for answers missing the brand, 25 pts for own-domain citations under 20%, 15 pts flag."""
    total_answers = max(1, total_answers)
    v = (missing_answers / total_answers) * 60
    v += max(0.0, (0.20 - own_citation_share) / 0.20) * 25
    v += 15 if stale_or_comp_slot else 0
    return round(min(100.0, v), 1)


def ad_volume_gap(prospect_live: int, competitor_live: list[int]) -> Optional[float]:
    """0-100, or None when no entity has a single ad (then the combined score uses AI visibility alone)."""
    comp_total = sum(competitor_live)
    if prospect_live + comp_total == 0:
        return None
    sov = prospect_live / (prospect_live + comp_total)
    v = (1 - sov) * 70 + min(30.0, competitor_multiple(prospect_live, competitor_live) * 15)
    return round(min(100.0, v), 1)


def competitor_multiple(prospect_live: int, competitor_live: list[int]) -> float:
    """Top competitor's live ads divided by the prospect's (prospect floor 1 so 0 vs 40 reads as 40x)."""
    top = max(competitor_live or [0])
    return round(top / max(1, prospect_live), 2)


def combined_gap_score(ai_gap: float, ad_gap: Optional[float]) -> int:
    if ad_gap is None:
        return int(round(ai_gap))
    return int(round(0.5 * ai_gap + 0.5 * ad_gap))


def draft_gate(*, crm_clear: bool, ai_calls_ok: int, combined: int, unbranded_prompts_missing: int,
               own_citation_share: float, competitor_took_slot: bool, stale_exec: bool,
               multiple: float, top_competitor_live: int) -> dict[str, Any]:
    """Draft a founder note only if the CRM gate passed, at least 8 of 10 AI calls worked, and one gap is real."""
    if not crm_clear:
        return {"draft": False, "reason": "crm_gate_blocked"}
    if ai_calls_ok < 8:
        return {"draft": False, "reason": "retry_needed"}
    reasons = []
    if combined >= 50:
        reasons.append(f"combined gap {combined}/100")
    if unbranded_prompts_missing >= 2:
        reasons.append(f"missing in {unbranded_prompts_missing} buyer prompts")
    if own_citation_share < 0.20:
        reasons.append(f"own pages are {round(own_citation_share * 100)}% of citations")
    if competitor_took_slot:
        reasons.append("a competitor took the slot")
    if stale_exec:
        reasons.append("stale exec info in AI answers")
    if multiple >= 2 and top_competitor_live >= 10:
        reasons.append(f"top competitor runs {multiple}x the ads")
    if not reasons:
        return {"draft": False, "reason": "no_gap"}
    return {"draft": True, "reason": "; ".join(reasons)}


# ---------- ad-library matching and counting ----------

def meta_rows_for(rows: list[dict[str, Any]], company: str, domain: str) -> list[dict[str, Any]]:
    """Keep a Meta Ad Library row only if its page name matches the company/domain stem OR a link in it
    points at the company's domain. Everything else is a name collision and is dropped."""
    want = {norm(company), norm(root_domain(domain).split(".")[0])}
    own = root_domain(domain)
    kept = []
    for r in rows or []:
        snap = r.get("snapshot") or {}
        page = norm(r.get("page_name") or snap.get("page_name") or "")
        links = [snap.get("link_url"), r.get("link_url")] + [c.get("link_url") for c in snap.get("cards") or []]
        link_hit = any(root_domain(u) == own for u in links if u)
        name_hit = bool(page) and any(w and len(w) >= 3 and (w == page or (w in page and len(page) - len(w) <= 6))
                                      for w in want)
        if name_hit or link_hit:
            kept.append(r)
    return kept


def linkedin_count(res: Any, name: str) -> tuple[Optional[int], str]:
    """LinkedIn ad search is a keyword search: count only ads whose advertiser equals the company."""
    if not isinstance(res, dict):
        return None, "linkedin lookup failed"
    ads = res.get("ads") or []
    k = norm(name)
    mine = [a for a in ads if k and norm(str(a.get("advertiser") or "")) == k]
    if ads and len(mine) == len(ads) and res.get("isLastPage") is False:
        tot = res.get("totalAds")
        if isinstance(tot, int) and len(ads) <= tot <= 200:
            return tot, ""
        return len(mine), f"more than one page; {len(mine)} is a floor"
    return len(mine), ""


def google_live_count(ads: list[dict[str, Any]], now: Optional[datetime] = None, days: int = 7) -> int:
    """Unique creativeIds whose lastShown is within the last N days."""
    now = now or datetime.now(timezone.utc)
    seen = set()
    for a in ads or []:
        cid = a.get("creativeId")
        if not cid or cid in seen:
            continue
        try:
            last = datetime.fromisoformat(str(a.get("lastShown")).replace("Z", "+00:00"))
            if last.tzinfo is None:
                last = last.replace(tzinfo=timezone.utc)
        except Exception:  # noqa: BLE001
            continue
        if (now - last).days < days:
            seen.add(cid)
    return len(seen)


# ---------- assembling and rendering ----------

def assemble(company: str, domain: str, answers: list[dict[str, Any]], competitors: list[dict[str, Any]],
             ad_counts: dict[str, dict[str, Optional[int]]], *, crm_clear: bool, stale_exec: bool = False) -> dict[str, Any]:
    """ad_counts: {domain: {"meta": n|None, "google": n|None, "linkedin": n|None}}. None = lookup failed."""
    vis = visibility_metrics(answers, company, domain, competitors)
    flag = stale_exec or vis["competitor_took_slot_answers"] > 0
    ai_gap = ai_visibility_gap(vis["missing_answers"], vis["own_citation_share"], flag,
                               total_answers=max(1, vis["ai_calls_ok"]))

    def live(d: str) -> int:
        return sum(v or 0 for v in (ad_counts.get(d) or {}).values())

    p_live = live(domain)
    c_live = [live(c["domain"]) for c in competitors]
    ad_gap = ad_volume_gap(p_live, c_live)
    mult = competitor_multiple(p_live, c_live)
    combined = combined_gap_score(ai_gap, ad_gap)
    top_i = max(range(len(c_live)), key=lambda i: c_live[i]) if c_live else None
    gate = draft_gate(crm_clear=crm_clear, ai_calls_ok=vis["ai_calls_ok"], combined=combined,
                      unbranded_prompts_missing=vis["unbranded_prompts_missing"],
                      own_citation_share=vis["own_citation_share"],
                      competitor_took_slot=vis["competitor_took_slot_answers"] > 0, stale_exec=stale_exec,
                      multiple=mult, top_competitor_live=max(c_live or [0]))
    return {
        "company": company, "domain": domain, "visibility": vis, "competitors": competitors,
        "ad_counts": ad_counts, "prospect_live_ads": p_live, "competitor_live_ads": c_live,
        "top_competitor": competitors[top_i]["name"] if top_i is not None and c_live[top_i] > 0 else None,
        "top_competitor_live_ads": max(c_live or [0]), "competitor_multiple": mult,
        "ai_visibility_gap": ai_gap, "ad_volume_gap": ad_gap, "combined_gap_score": combined,
        "stale_exec": stale_exec, "gate": gate,
    }


def _fmt(n: Optional[int]) -> str:
    return "unverified" if n is None else str(n)


def render_markdown(s: dict[str, Any], run_date: str) -> str:
    v = s["visibility"]
    lines = [
        f"# AI Visibility + Ad-Gap Snapshot: {s['company']}",
        "",
        f"**Combined gap score: {s['combined_gap_score']}/100** (higher = bigger gap)  ",
        f"AI visibility gap {s['ai_visibility_gap']}/100 · Ad-volume gap "
        f"{'n/a (0 ads across set)' if s['ad_volume_gap'] is None else str(s['ad_volume_gap']) + '/100'}",
        "",
        "## Ad volume (live ads, Meta + Google + LinkedIn)",
        "",
        "| Brand | Meta | Google | LinkedIn | Total live |",
        "|---|---|---|---|---|",
    ]
    rows = [(s["company"], s["domain"])] + [(c["name"], c["domain"]) for c in s["competitors"]]
    for name, d in rows:
        c = s["ad_counts"].get(d) or {}
        total = sum(x or 0 for x in c.values())
        lines.append(f"| {name} | {_fmt(c.get('meta'))} | {_fmt(c.get('google'))} | {_fmt(c.get('linkedin'))} | {total} |")
    if s["top_competitor"]:
        lines += ["", f"Top competitor **{s['top_competitor']}** runs **{s['top_competitor_live_ads']}** live ads vs "
                      f"**{s['prospect_live_ads']}** ({s['competitor_multiple']}x)."]
    lines += [
        "",
        "## AI answers (5 buyer prompts x ChatGPT + Perplexity)",
        "",
        f"- Named in **{v['answers_with_brand']} of {v['ai_calls_ok']}** answers; missing from "
        f"**{v['unbranded_prompts_missing']} of 4** unbranded buyer prompts on at least one engine.",
        f"- Own pages were **{v['own_citations']} of {v['citations_total']}** cited sources "
        f"({round(v['own_citation_share'] * 100)}%).",
        f"- A competitor took the slot in **{v['competitor_took_slot_answers']}** answers that skipped {s['company']}.",
    ]
    if s.get("stale_exec"):
        lines.append("- AI answers show outdated leadership or company info.")
    lines += ["", "## Competitors the AI answers name", "", "| Competitor | Answers naming it | Citations |", "|---|---|---|"]
    for c in s["competitors"]:
        lines.append(f"| {c['name']} ({c['domain']}) | {v['competitor_named_in'].get(c['name'], 0)} | {c.get('citations', 0)} |")
    lines += ["", "## Top 3 fixes", ""]
    lines += [f"{i}. {f}" for i, f in enumerate(top_fixes(s), 1)]
    lines += ["", f"_Method: {METHOD_NOTE} Run {run_date}. Ad counts are live ads in each public ad library on that day; "
                  "'unverified' means the lookup failed._", ""]
    return "\n".join(lines)


def top_fixes(s: dict[str, Any]) -> list[str]:
    v = s["visibility"]
    fixes = []
    if v["unbranded_prompts_missing"] >= 2:
        fixes.append("Publish one comparison or 'best of' page per missing buyer prompt, with first-party proof AI engines can cite.")
    if v["own_citation_share"] < 0.20:
        fixes.append("Give AI engines your own pages to cite: leader bios, case studies with numbers, and a facts page.")
    if s.get("stale_exec"):
        fixes.append("Correct outdated leadership info at the sources AI answers cite (site, profiles, directories).")
    if s["top_competitor"] and s["competitor_multiple"] >= 2:
        fixes.append(f"Close the ad gap: test 5 to 10 ads on the channel where {s['top_competitor']} spends most.")
    if v["competitor_took_slot_answers"]:
        fixes.append("Target the exact prompts competitors win with pages and third-party mentions.")
    fixes.append("Re-run this snapshot in 30 days to see whether the gap closed.")
    return fixes[:3]


def founder_note(s: dict[str, Any], first_name: str = "there", signer: str = "") -> str:
    """4 plain-text lines. Leads with the numeric ad-volume gap when there is one. Every number comes from s."""
    v = s["visibility"]
    out = []
    if s["top_competitor"] and s["top_competitor_live_ads"] > s["prospect_live_ads"]:
        out.append(f"Hi {first_name}, {s['top_competitor']} is running {s['top_competitor_live_ads']} live ads across "
                   f"Meta, Google and LinkedIn; {s['company']} is running {s['prospect_live_ads']}.")
    else:
        out.append(f"Hi {first_name}, I ran {s['company']} through 10 ChatGPT and Perplexity buyer questions.")
    out.append(f"{s['company']} showed up in {v['answers_with_brand']} of {v['ai_calls_ok']} answers, and only "
               f"{v['own_citations']} of {v['citations_total']} cited sources were your own pages.")
    if s["competitors"]:
        names = ", ".join(c["name"] for c in s["competitors"][:3])
        out.append(f"The AI answers keep naming {names} instead.")
    else:
        out.append("The answers mostly cite directories and third-party lists instead.")
    out.append("I have a 1-page snapshot with the 3 fixes; want me to send it over?" + (f"\n{signer}" if signer else ""))
    return "\n".join(out)


def render_html(md_text: str, title: str) -> str:
    """Minimal standalone card (no external assets) so the snapshot opens on a phone."""
    body = []
    for line in md_text.splitlines():
        esc = html.escape(line)
        esc = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc)
        esc = re.sub(r"_(.+)_$", r"<i>\1</i>", esc)
        if line.startswith("# "):
            body.append(f"<h1>{esc[2:]}</h1>")
        elif line.startswith("## "):
            body.append(f"<h2>{esc[3:]}</h2>")
        elif line.startswith("|") and not set(line) <= set("|- "):
            cells = [c.strip() for c in esc.strip("|").split("|")]
            body.append("<div class=row>" + "".join(f"<span>{c}</span>" for c in cells) + "</div>")
        elif line.strip() and not set(line) <= set("|- "):
            body.append(f"<p>{esc}</p>")
    css = ("body{font-family:Inter,Arial,sans-serif;max-width:760px;margin:24px auto;padding:0 16px;color:#111;background:#fafaf7}"
           "h1{font-size:24px;border-bottom:3px solid #F27038;padding-bottom:6px}h2{font-size:17px;margin-top:22px}"
           ".row{display:grid;grid-template-columns:2fr repeat(4,1fr);gap:6px;font-size:14px;padding:4px 0;border-bottom:1px solid #e5e5e0}"
           "p{font-size:15px;line-height:1.45}b{color:#000}")
    return (f"<!doctype html><html><head><meta charset=utf-8><meta name=viewport content='width=device-width'>"
            f"<title>{html.escape(title)}</title><style>{css}</style></head><body>{''.join(body)}</body></html>")
