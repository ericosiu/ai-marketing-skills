#!/usr/bin/env python3
"""Trial Concierge, part 2: the nudge drafts. One short email per stall state.

Every sentence is built from a real field (signup day, template, sessions, calls, services, connected accounts) or
from config.json (product name, links, the first question, the per-account asks). Nothing is invented.
Drafts only: this module never sends anything.
"""
import datetime as dt
from urllib.parse import urlencode


def _utm(state, extra=None):
    q = {"utm_source": "trial-concierge", "utm_medium": "email", "utm_campaign": state.lower()}
    return urlencode({**(extra or {}), **q})


def pretty_day(day):
    d = dt.date.fromisoformat(day)
    return f"{d.strftime('%b')} {d.day}"


def svc_list(services):
    names = [s.capitalize() for s in services]
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def _plural(n, word):
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def draft(feat, cfg):
    """-> dict(subject, body, cta_label, cta_url, fields_used) for one stall state."""
    st = feat["stall_state"]
    product, base, paths = cfg["product_name"], cfg["app_base_url"].rstrip("/"), cfg["paths"]
    tpl, tname, sig = feat.get("template"), feat.get("template_name"), cfg["signoff"]
    reply = "If something got in the way, just reply and tell us what. A person reads every reply."
    if st == "NEVER_CONNECTED":
        used = ["signup_day", "template"]
        if tpl:
            url = f"{base}/?{_utm(st, {'template': tpl})}"
            what = f" from the {tname or tpl} template"
            step = f"Setup takes about two minutes, and it ends with {tname} ready to run:" if tname else "Setup takes about two minutes:"
            used.append("template_name")
        else:
            url = f"{base}{paths['setup']}?{_utm(st)}"
            what, step = "", "Setup takes about two minutes:"
        opener = f"You made a {product} account on {pretty_day(feat['signup_day'])}{what}, and nothing is connected to it yet."
        body = f"hey,\n\n{opener}\n\n{step}\n{url}\n\n{reply}\n\n{sig}"
        return dict(subject=f"nothing is connected to your {product} account yet", body=body,
                    cta_label="finish setup (about 2 minutes)", cta_url=url, fields_used=used)
    if st == "CONNECTED_NO_CALL":
        n = feat["sessions_total"]
        url = f"{base}{paths['activity']}?{_utm(st)}"
        used = ["first_session_day", "sessions_total", "calls_total"]
        opener = (f"You first connected to {product} on {pretty_day(feat['first_session_day'])} and have opened "
                  f"{_plural(n, 'session')} since, but nothing has run yet.") if feat.get("first_session_day") else \
                 f"You are connected to {product}, but nothing has run yet."
        tline = f"\n\nYou came in through the {tname} template, which should be able to start right away." if tname else ""
        if tname:
            used.append("template_name")
        body = (f"hey,\n\n{opener}{tline}\n\nOne step: ask it this. It needs no account of yours:\n\n\"{cfg['first_question']}\"\n\n"
                f"Every run leaves a receipt on your activity page:\n{url}\n\n"
                f"If it errors or does nothing, reply with what it said and we will fix it from our side.\n\n{sig}")
        return dict(subject="you are connected, but nothing has run yet", body=body,
                    cta_label="ask your first question", cta_url=url, fields_used=used)
    if st == "FIRST_CALL_THEN_SILENCE":
        calls = feat["calls_total"]
        used = ["last_call_day", "calls_total", "call_days", "services_used", "providers_connected"]
        sv = svc_list(feat.get("services_used") or [])
        verb = "ran" if feat.get("first_useful_result_day") else "made"
        opener = (f"You {verb} {_plural(calls, 'call')} through {product}{f' ({sv})' if sv else ''}, "
                  f"the last one on {pretty_day(feat.get('last_call_day') or feat.get('first_useful_result_day') or feat['signup_day'])}, and it has been quiet since.")
        asks = cfg.get("connect_asks", {})
        provs = [p for p in (feat.get("providers_connected") or []) if p in asks]
        if provs:
            name, ask = asks[provs[0]]
            url = f"{base}{paths['activity']}?{_utm(st)}"
            step = f"You have already connected {name}. Ask:\n\n\"{ask}\"\n\nEvery read shows up on your activity page:\n{url}"
            label = f"ask about your {name} data"
        else:
            key = cfg.get("default_connect") or next(iter(asks))
            name, ask = asks[key]
            url = f"{base}{paths['connect']}?{_utm(st, {'connect': key})}"
            step = (f"The next step is to connect one account of your own, so it reads your data and not only public tools. "
                    f"{name} is the quickest:\n{url}\n\nThen ask:\n\n\"{ask}\"")
            label = f"connect {name} (about 2 minutes)"
        body = f"hey,\n\n{opener}\n\n{step}\n\n{reply}\n\n{sig}"
        return dict(subject=f"{product} has gone quiet. here is the next step", body=body,
                    cta_label=label, cta_url=url, fields_used=used)
    raise ValueError(f"no nudge for state {st}")
