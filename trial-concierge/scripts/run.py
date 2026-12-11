#!/usr/bin/env python3
"""Trial Concierge, part 3: today's queue + ledger. Drafts only. Nothing in here can send.

  python3 scripts/run.py queue --today 2026-12-10 [--record] [--cap 25] [--config PATH] [--ledger PATH] [--raw DIR] [--out DIR]
  python3 scripts/run.py mark-sent --org ACCOUNT_ID --today 2026-12-10   # your send step calls this after a real send

Writes out/queue-<today>.jsonl (one line per account to nudge) and out/skipped-<today>.jsonl (why everyone else was left out).
Ledger: an account queued or sent in the last 7 days is never queued again; at most 3 nudges ever.
Without --record the ledger is only read, so a preview run cannot block a real run.
"""
import argparse, json, sys, datetime as dt
from pathlib import Path
from collections import Counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import config
import stall_detector as sd
import nudges

WORK = config.WORK
LEDGER_DAYS = 7
LIFETIME_CAP = 3
QUEUE_STATES = {"NEVER_CONNECTED", "CONNECTED_NO_CALL", "FIRST_CALL_THEN_SILENCE"}
SEND_TIME_CHECKS = [
    "resolve the recipient from your own user database (the queue holds no address)",
    "skip if the person or account unsubscribed",
    "skip if the address is on your suppression or bounce list",
    "skip if any other lifecycle email went to the person in the last 48 hours",
    "re-read the stall state just before sending; skip if it changed (they called, connected or came back)",
    "skip if the account signed up less than 24 hours ago (queue data is day-grain)",
    "skip internal and test accounts",
]


def read_ledger(path):
    p = Path(path)
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def priority(f):
    s = 3 if f.get("free_mail") is False else 0
    s += 2 if f.get("template") else 0
    s += {"FIRST_CALL_THEN_SILENCE": 3, "CONNECTED_NO_CALL": 2, "NEVER_CONNECTED": 1}[f["stall_state"]]
    s += 2 if f["age_days"] <= 3 else (1 if f["age_days"] <= 5 else 0)
    s += 1 if f.get("calls_total", 0) >= 20 else 0
    return s


def build_queue(today, raw_dir, ledger, cap, cfg):
    today_d = dt.date.fromisoformat(today)
    rows = sd.detect(today, raw_dir, cfg)
    team = {d.lower() for d in cfg.get("team_domains", [])}
    recent, count = {}, Counter()
    for e in ledger:
        count[e["org_id"]] += 1
        if (today_d - dt.date.fromisoformat(e["date"])).days < LEDGER_DAYS and e["status"] in ("queued", "sent"):
            recent[e["org_id"]] = e
    queue, skipped = [], []
    for f in rows:
        st = f["stall_state"]
        base = {"org_id": f["org_id"], "stall_state": st, "reason": f["stall_reason"]}
        dom = f.get("email_domain")
        if st not in QUEUE_STATES:
            skipped.append({**base, "skip": "not_a_nudge_state"}); continue
        if not f["has_contact"]:
            skipped.append({**base, "skip": "no_contact_on_profile"}); continue
        if dom and dom.lower() in team:
            skipped.append({**base, "skip": "team_domain"}); continue
        if f.get("free_mail"):  # personal inboxes are never queued: work domains only
            skipped.append({**base, "skip": "free_mail_domain", "email_domain": dom}); continue
        if f["age_days"] < 1:
            skipped.append({**base, "skip": "too_new"}); continue
        if f["org_id"] in recent:
            skipped.append({**base, "skip": f"ledger_{LEDGER_DAYS}d", "last": recent[f["org_id"]]["date"]}); continue
        if count[f["org_id"]] >= LIFETIME_CAP:
            skipped.append({**base, "skip": "lifetime_cap"}); continue
        d = nudges.draft(f, cfg)
        queue.append({
            "run_date": today, "org_id": f["org_id"], "stall_state": st, "reason": f["stall_reason"],
            "priority": priority(f), "signup_day": f["signup_day"], "age_days": f["age_days"],
            "template": f["template"], "email_domain": dom, "free_mail": f["free_mail"],
            "features": {k: f[k] for k in ("first_session_day", "sessions_total", "connections_added", "providers_connected",
                                            "first_call_day", "last_call_day", "calls_total", "call_days", "calls_day1",
                                            "calls_day2", "calls_day3", "services_used", "last_activity_day")},
            "draft": {"from_hint": cfg["signoff"], "reply_to": cfg["reply_to"], "subject": d["subject"],
                      "body_text": d["body"], "cta_label": d["cta_label"], "cta_url": d["cta_url"]},
            "data_fields_used": d["fields_used"],
            "recipient": "resolve_at_send_time",
            "send_time_checks": SEND_TIME_CHECKS,
            "status": "draft_pending_approval", "sent": False,
        })
    queue.sort(key=lambda q: (-q["priority"], q["signup_day"], q["org_id"]))
    for o in queue[cap:]:
        skipped.append({"org_id": o["org_id"], "stall_state": o["stall_state"], "reason": o["reason"], "skip": "daily_cap"})
    return rows, queue[:cap], skipped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["queue", "mark-sent"])
    ap.add_argument("--today", default=dt.date.today().isoformat())
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--cap", type=int)
    ap.add_argument("--config")
    ap.add_argument("--ledger", default=str(WORK / "ledger.jsonl"))
    ap.add_argument("--raw", default=str(WORK / "raw"))
    ap.add_argument("--out", default=str(WORK / "out"))
    ap.add_argument("--org")
    a = ap.parse_args()
    if a.cmd == "mark-sent":
        if not a.org:
            sys.exit("--org required")
        Path(a.ledger).parent.mkdir(parents=True, exist_ok=True)
        with open(a.ledger, "a") as fh:
            fh.write(json.dumps({"org_id": a.org, "date": a.today, "status": "sent"}) + "\n")
        print("marked sent", a.org); return
    cfg = config.load(a.config)
    cap = a.cap if a.cap is not None else cfg.get("daily_cap", 25)
    rows, queue, skipped = build_queue(a.today, a.raw, read_ledger(a.ledger), cap, cfg)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / f"queue-{a.today}.jsonl").write_text("".join(json.dumps(q) + "\n" for q in queue))
    (out / f"skipped-{a.today}.jsonl").write_text("".join(json.dumps(s) + "\n" for s in skipped))
    if a.record:
        Path(a.ledger).parent.mkdir(parents=True, exist_ok=True)
        with open(a.ledger, "a") as fh:
            for q in queue:
                fh.write(json.dumps({"org_id": q["org_id"], "date": a.today, "status": "queued", "state": q["stall_state"]}) + "\n")
    summary = {"today": a.today, "signups_in_data": len(rows), "by_state": dict(Counter(r["stall_state"] for r in rows)),
               "queued": len(queue), "queued_by_state": dict(Counter(q["stall_state"] for q in queue)),
               "skipped_by_reason": dict(Counter(s["skip"] for s in skipped)), "recorded_in_ledger": a.record, "sends": 0}
    (out / f"summary-{a.today}.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
