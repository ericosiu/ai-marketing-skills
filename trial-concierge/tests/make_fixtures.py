#!/usr/bin/env python3
"""Writes synthetic Mixpanel Run-Query outputs into tests/fixtures/raw/. No real orgs, domains or people.
Domains use the reserved .example TLD. Re-run after changing the cases below."""
import json, datetime as dt
from pathlib import Path

OUT = Path(__file__).resolve().parent / "fixtures" / "raw"
START, END = dt.date(2026, 11, 18), dt.date(2026, 12, 11)
DAYS = [(START + dt.timedelta(days=i)).isoformat() for i in range((END - START).days + 1)]

# org -> signup day, template, domain, sessions {day: n}, calls {day: n}, providers, services
CASES = {
    "acct_fx_never":      ("2026-12-06", "seo-audit", "acme.example", {}, {}, [], []),
    "acct_fx_never2":     ("2026-12-08", None, "northwind.example", {}, {}, [], []),
    "acct_fx_connected":  ("2026-12-07", None, "globex.example", {"2026-12-07": 4, "2026-12-08": 2}, {}, [], []),
    "acct_fx_silent":     ("2026-12-05", "lead-research", "initech.example", {"2026-12-05": 3}, {"2026-12-05": 6}, ["hubspot"], ["apify", "apollo"]),
    "acct_fx_silent2":    ("2026-12-04", None, "umbrella.example", {"2026-12-04": 1}, {"2026-12-04": 2, "2026-12-05": 1}, [], ["dataforseo"]),
    "acct_fx_freemail":   ("2026-12-06", None, "gmail.com", {}, {}, [], []),
    "acct_fx_active":     ("2026-12-04", None, "hooli.example", {"2026-12-09": 5}, {"2026-12-04": 3, "2026-12-07": 4, "2026-12-09": 9}, [], ["google"]),
    "acct_fx_lapsed":     ("2026-12-01", None, "vandelay.example", {}, {"2026-12-01": 5, "2026-12-02": 5, "2026-12-03": 5}, [], ["exa"]),
    "acct_fx_old":        ("2026-11-20", None, "stark.example", {}, {}, [], []),
    "acct_fx_nocontact":  ("2026-12-06", None, None, {}, {}, [], []),
    "acct_fx_today":      ("2026-12-10", None, "wayne.example", {}, {}, [], []),
}


def row(key, series):
    return [key] + [series.get(d, 0) for d in DAYS]


def results(blocks):
    return "untrusted-data banner line\n" + json.dumps({"results": {
        name: {"headers": ["breakdown"] + DAYS, "rows": rows} for name, rows in blocks.items()}})


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    su = [row("$overall", {})]
    act = {k: [row("$overall", {})] for k in ("A. session [Total Events]", "B. connection_added [Total Events]",
                                               "C. first_useful_result [Total Events]", "D. activated [Total Events]",
                                               "E. active_day [Sum of calls]")}
    tc, conn, svc, dom = [row("$overall", {})], [row("$overall", {})], [row("$overall", {})], {}
    for org, (day, tpl, domain, sess, calls, provs, svcs) in CASES.items():
        su += [row(f"{org}, $overall", {day: 1}), row(f"{org}, {tpl or 'undefined'}", {day: 1})]
        if sess:
            act["A. session [Total Events]"].append(row(org, sess))
        if calls:
            act["E. active_day [Sum of calls]"].append(row(org, calls))
            tc.append(row(org, calls))
            if svcs:
                svc.append(row(f"{org}, {','.join(svcs)}", calls))
        for p in provs:
            conn.append(row(f"{org}, {p}", {day: 1}))
            act["B. connection_added [Total Events]"].append(row(org, {day: 1}))
        if domain:
            dom[org] = domain
    (OUT / "signed_up.txt").write_text(results({"signed_up [Total Events]": su}))
    (OUT / "activity.txt").write_text(results(act))
    (OUT / "toolcalls.txt").write_text(results({"tool_call [Total Events]": tc}))
    (OUT / "conn_provider.txt").write_text(results({"connection_added [Total Events]": conn}))
    (OUT / "calls_services.txt").write_text(results({"active_day [Sum of calls]": svc}))
    (OUT / "email_domains.json").write_text(json.dumps(dom, indent=1) + "\n")


if __name__ == "__main__":
    main()
