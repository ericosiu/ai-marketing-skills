#!/usr/bin/env python3
"""Phone PNG of the queue: counts by stall state + up to 5 example nudges. No addresses. Company domains only.
Usage: python3 scripts/render_preview.py YYYY-MM-DD [OUT_DIR]. Needs Pillow and headless Chrome (google-chrome on PATH)."""
import json, os, sys, html, subprocess, datetime as dt
from pathlib import Path
from PIL import Image, ImageChops
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import config
WORK = config.WORK
today = sys.argv[1]
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else WORK / "out"
summ = json.loads((OUT / f"summary-{today}.json").read_text())
queue = [json.loads(l) for l in (OUT / f"queue-{today}.jsonl").read_text().splitlines()]
# Up to 5 examples: the top-priority draft per stall state first, then the next highest priority.
picked = []
for st in ("FIRST_CALL_THEN_SILENCE", "CONNECTED_NO_CALL", "NEVER_CONNECTED"):
    picked += [q for q in queue if q["stall_state"] == st][:1]
picked += [q for q in queue if q not in picked][: max(0, 5 - len(picked))]
LABEL = {"NEVER_CONNECTED": ("Never connected", "#c2410c"), "CONNECTED_NO_CALL": ("Connected, no call", "#b45309"),
         "FIRST_CALL_THEN_SILENCE": ("First call, then silence", "#1d4ed8")}
bs = summ["by_state"]
rows = "".join(f'<div class="row"><span class="chip" style="background:{LABEL[s][1]}">{LABEL[s][0]}</span><b>{bs.get(s,0)}</b></div>' for s in LABEL)
other = [("Active (left alone)", bs.get("ACTIVE", 0)), ("Lapsed regulars (3+ call days)", bs.get("LAPSED_ESTABLISHED", 0)),
         ("Signed up today (wait)", bs.get("TOO_EARLY", 0)), ("Outside the window", bs.get("OUT_OF_WINDOW", 0))]
orow = "".join(f'<div class="row small"><span>{a}</span><b>{b}</b></div>' for a, b in other)
cards = ""
for q in picked:
    lab, col = LABEL[q["stall_state"]]
    d = q["draft"]
    body = html.escape(d["body_text"]).replace("\n", "<br>")
    import re
    body = re.sub(r"(https://[^\s<]+)", lambda m: '<span class="url">' + html.escape(m.group(1).split("?")[0] + ("?…" if "?" in m.group(1) else "")) + "</span>", body)
    tpl = q["template"] or "no template"
    cards += f'''<div class="card"><div class="meta"><span class="chip" style="background:{col}">{lab}</span> <span class="dom">{html.escape(q["email_domain"])}</span></div>
<div class="why">Why: {html.escape(q["reason"])} &middot; {html.escape(tpl)}</div>
<div class="mail"><div class="subj">{html.escape(d["subject"])}</div><div class="body">{body}</div></div>
<div class="cta">Next step: {html.escape(d["cta_label"])}</div></div>'''
page = f'''<!doctype html><meta charset=utf-8><style>
body{{margin:0;background:#0f172a;font-family:-apple-system,Inter,Helvetica,Arial,sans-serif;width:430px;color:#0f172a}}
.wrap{{padding:18px 14px 24px}}
h1{{color:#fff;font-size:22px;margin:4px 0 2px}}.sub{{color:#94a3b8;font-size:13px;margin-bottom:14px}}
.box{{background:#fff;border-radius:14px;padding:12px 14px;margin-bottom:12px}}
.row{{display:flex;justify-content:space-between;align-items:center;padding:6px 0;font-size:16px;border-bottom:1px solid #eef2f7}}
.row:last-child{{border:0}}.row.small{{font-size:13px;color:#475569}}
.chip{{color:#fff;border-radius:999px;padding:3px 10px;font-size:12px;font-weight:600}}
.card{{background:#fff;border-radius:14px;padding:12px 14px;margin-bottom:12px}}
.dom{{font-weight:700;font-size:14px;margin-left:6px}}.why{{font-size:12px;color:#64748b;margin:6px 0 8px}}
.mail{{background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:10px}}
.subj{{font-weight:700;font-size:14px;margin-bottom:6px}}.body{{font-size:13px;line-height:1.45;color:#1e293b}}
.url{{color:#2563eb;text-decoration:underline}}.cta{{margin-top:8px;font-size:12px;font-weight:700;color:#166534}}
.ph{{font-size:13px;line-height:1.45}}.ph li{{margin-bottom:3px}}.tag{{display:inline-block;background:#fde68a;color:#78350f;border-radius:6px;padding:2px 8px;font-size:11px;font-weight:700}}
</style><div class=wrap>
<h1>Trial Concierge preview</h1><div class=sub>Data through {today} &middot; {summ["signups_in_data"]} signups in the window &middot; nothing sent</div>
<div class=box><div style="font-weight:700;margin-bottom:4px">Today's queue: {summ["queued"]} nudges</div>{rows}</div>
<div class=box><div style="font-weight:700;margin-bottom:4px;font-size:13px;color:#475569">Not nudged</div>{orow}</div>
<div class=sub style="margin:6px 2px">5 example drafts (every line comes from a real field)</div>
{cards}
</div>'''
(OUT / f"preview-{today}.html").write_text(page)
png = OUT / f"preview-{today}.png"
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                "--window-size=430,6000", f"--screenshot={png}", f"file://{OUT/f'preview-{today}.html'}"], check=True,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
im = Image.open(png).convert("RGB")
bg = Image.new("RGB", im.size, (15, 23, 42))
bbox = ImageChops.difference(im, bg).getbbox()
im = im.crop((0, 0, im.width, min(im.height, (bbox[3] if bbox else im.height) + 40)))
im.save(png)
print(png, im.size)
