#!/usr/bin/env python3
"""Trial Concierge, part 1: the stall detector. Read-only, local, no network.

Input: saved analytics exports (daily counts by account) in $TRIAL_CONCIERGE_HOME/raw/. The parser reads the
Mixpanel Insights "results" JSON shape: {"results": {"<series name>": {"headers": ["breakdown", day, ...], "rows": [...]}}}.
Any analytics tool works if you export into that shape. See SKILL.md for the six files.

Stall states (checked in this order, as of `today`):
  TOO_EARLY                 signed up today. Day-grain data cannot show hours, so wait for tomorrow.
  OUT_OF_WINDOW             signed up more than window_days ago. Counted, never queued.
  NEVER_CONNECTED           no session, no connection, no call. Account only.
  CONNECTED_NO_CALL         a session or a connection exists, but no call and no first useful result.
  ACTIVE                    a call yesterday or today. Left alone.
  LAPSED_ESTABLISHED        3 or more days with calls, then quiet. Counted, never queued.
  FIRST_CALL_THEN_SILENCE   1 or 2 days with calls, then 2 full days with no call (today is partial).
"""
import json, re, sys, datetime as dt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import config

FREE_MAIL = {"gmail.com", "googlemail.com", "yahoo.com", "outlook.com", "hotmail.com", "icloud.com", "me.com", "msn.com",
             "protonmail.com", "proton.me", "aol.com", "live.com", "pm.me", "gmx.com", "yandex.com",
             "ymail.com", "rocketmail.com", "mail.com", "zoho.com", "gmx.net", "hotmail.co.uk", "yahoo.co.uk", "qq.com", "163.com"}
SILENCE_DAYS = 2  # full quiet days (today excluded) before a first-call org counts as silent
STATES = ["NEVER_CONNECTED", "CONNECTED_NO_CALL", "FIRST_CALL_THEN_SILENCE", "ACTIVE", "LAPSED_ESTABLISHED", "TOO_EARLY", "OUT_OF_WINDOW"]


def load_results(path):
    txt = Path(path).read_text()
    i = txt.find('{"results"')
    if i < 0:
        raise SystemExit(f"no results object in {path}")
    obj, _ = json.JSONDecoder().raw_decode(txt[i:])
    return obj["results"]


def series_by_breakdown(path, series_index=0):
    """-> {key_tuple: {day: value}}. Skips $overall rows. Keys split on ', ' (account id first)."""
    body = list(load_results(path).values())[series_index]
    days = [h[:10] for h in body["headers"][1:]]
    out = {}
    for row in body["rows"]:
        key = row[0]
        if key == "$overall" or key.endswith("$overall"):
            continue
        parts = tuple(key.split(", ", 1)) if ", " in key else (key,)
        out[parts] = {d: v for d, v in zip(days, row[1:]) if isinstance(v, (int, float)) and v}
    return out


def named_series(path):
    res = {}
    for name, body in load_results(path).items():
        m = re.match(r"^[A-Z]\.\s+([A-Za-z0-9_]+)", name)
        ev = m.group(1) if m else name.split(" ")[0]
        days = [h[:10] for h in body["headers"][1:]]
        res[ev] = {row[0]: {x: v for x, v in zip(days, row[1:]) if isinstance(v, (int, float)) and v}
                   for row in body["rows"] if row[0] != "$overall"}
    return res


def D(s):
    return dt.date.fromisoformat(s)


def build_features(raw_dir, cfg):
    raw_dir = Path(raw_dir)
    catalog = cfg.get("templates", {})
    orgs = {}
    for (org, tpl), days in series_by_breakdown(raw_dir / "signed_up.txt").items():
        for d in days:
            o = orgs.setdefault(org, {"org_id": org, "signup_day": d, "template_raw": tpl})
            if d < o["signup_day"]:
                o["signup_day"], o["template_raw"] = d, tpl
    act = named_series(raw_dir / "activity.txt")
    tc = named_series(raw_dir / "toolcalls.txt").get("tool_call", {})
    conn = series_by_breakdown(raw_dir / "conn_provider.txt")
    svc = series_by_breakdown(raw_dir / "calls_services.txt")
    ep = raw_dir / "email_domains.json"  # account -> email domain only; the address itself is never stored
    domains = json.loads(ep.read_text()) if ep.exists() else {}
    rows = {}
    for org, o in orgs.items():
        sessions = act.get("session", {}).get(org, {})
        conns = act.get("connection_added", {}).get(org, {})
        fur = act.get("first_useful_result", {}).get(org, {})
        adcalls, tcalls = act.get("active_day", {}).get(org, {}), tc.get(org, {})
        calls = {d: max(adcalls.get(d, 0), tcalls.get(d, 0)) for d in set(adcalls) | set(tcalls)}
        tpl = None if o["template_raw"] in ("undefined", "$overall", "", None) else o["template_raw"]
        sd = D(o["signup_day"])
        dom = domains.get(org)
        f = {
            "org_id": org, "signup_day": o["signup_day"], "template": tpl,
            "template_name": (catalog.get(tpl) or {}).get("name") if tpl else None,
            "email_domain": dom, "free_mail": (dom in FREE_MAIL) if dom else None, "has_contact": dom is not None,
            "first_session_day": min(sessions) if sessions else None, "sessions_total": int(sum(sessions.values())),
            "connections_added": int(sum(conns.values())),
            "providers_connected": sorted({p for (oo, p) in conn if oo == org and p not in ("$overall", "undefined")}),
            "first_call_day": min(calls) if calls else None, "last_call_day": max(calls) if calls else None,
            "calls_total": int(sum(calls.values())), "call_days": len(calls),
            "calls_day1": int(calls.get(sd.isoformat(), 0)),
            "calls_day2": int(calls.get((sd + dt.timedelta(days=1)).isoformat(), 0)),
            "calls_day3": int(calls.get((sd + dt.timedelta(days=2)).isoformat(), 0)),
            "first_useful_result_day": min(fur) if fur else None,
            "activated": bool(act.get("activated", {}).get(org)),
            "services_used": sorted({s for (oo, sv), dd in svc.items() if oo == org and dd for s in sv.split(",")
                                     if s and s not in ("$overall", "undefined")}),
            "last_session_day": max(sessions) if sessions else None,
        }
        la = [x for x in (f["last_session_day"], f["last_call_day"]) if x]
        f["last_activity_day"] = max(la) if la else None
        rows[org] = f
    return rows


def classify(f, today, window_days=10):
    today = D(today) if isinstance(today, str) else today
    sd = D(f["signup_day"])
    age = (today - sd).days
    if age <= 0:
        return "TOO_EARLY", "signed up today"
    if age > window_days:
        return "OUT_OF_WINDOW", f"signed up {age} days ago, window is {window_days}"
    has_call = f["calls_total"] > 0 or f["first_useful_result_day"] is not None
    connected = f["sessions_total"] > 0 or f["connections_added"] > 0
    if not has_call:
        if not connected:
            return "NEVER_CONNECTED", f"signed up {age} day(s) ago, no session, no connection, no call"
        return "CONNECTED_NO_CALL", f"connected ({f['sessions_total']} session(s), {f['connections_added']} connection(s)) but no call in {age} day(s)"
    # A first useful result with no recorded call day still counts as the last call (Codex review, PR #169).
    lc = f["last_call_day"] or f["first_useful_result_day"]
    last_call = D(lc) if lc else sd
    if (today - last_call).days <= 1:
        return "ACTIVE", "a call yesterday or today"
    if f["call_days"] >= 3:
        return "LAPSED_ESTABLISHED", f"{f['call_days']} days with calls, last call {last_call.isoformat()}"
    silent_full_days = (today - last_call).days - 1  # full days with no call, not counting today
    if silent_full_days < SILENCE_DAYS:
        return "ACTIVE", f"last call {last_call.isoformat()}, only {silent_full_days} full quiet day(s) so far"
    return "FIRST_CALL_THEN_SILENCE", f"{f['calls_total']} call(s) on {f['call_days']} day(s), none since {last_call.isoformat()}"


def detect(today, raw_dir=None, cfg=None):
    cfg = cfg or config.load()
    raw_dir = raw_dir or config.WORK / "raw"
    out = []
    for f in build_features(raw_dir, cfg).values():
        st, why = classify(f, today, cfg.get("window_days", 10))
        f = dict(f, age_days=(D(today) - D(f["signup_day"])).days, stall_state=st, stall_reason=why)
        out.append(f)
    out.sort(key=lambda r: (r["signup_day"], r["org_id"]))
    return out


if __name__ == "__main__":
    from collections import Counter
    today = sys.argv[1] if len(sys.argv) > 1 else dt.date.today().isoformat()
    rows = detect(today)
    (config.WORK / "out").mkdir(parents=True, exist_ok=True)
    json.dump(rows, open(config.WORK / "out" / f"features-{today}.json", "w"), indent=1)
    print(Counter(r["stall_state"] for r in rows))
