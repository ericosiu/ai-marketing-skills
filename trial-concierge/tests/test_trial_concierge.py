import json, re, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import config, stall_detector as sd, nudges, run

FIX = Path(__file__).resolve().parent / "fixtures" / "raw"  # synthetic, .example domains only (make_fixtures.py)
CFG = json.loads((ROOT / "config.example.json").read_text())
T = "2026-12-10"


def feat(**kw):
    f = dict(org_id="acct_x", signup_day="2026-12-06", template=None, template_name=None, email_domain="acme.example",
             free_mail=False, has_contact=True, first_session_day=None, sessions_total=0, connections_added=0,
             providers_connected=[], first_call_day=None, last_call_day=None, calls_total=0, call_days=0, calls_day1=0,
             calls_day2=0, calls_day3=0, first_useful_result_day=None, activated=False, services_used=[],
             last_session_day=None, last_activity_day=None)
    f.update(kw)
    return f


class Classify(unittest.TestCase):
    def test_states(self):
        c = lambda **kw: sd.classify(feat(**kw), T)[0]
        self.assertEqual(c(), "NEVER_CONNECTED")
        self.assertEqual(c(sessions_total=3, first_session_day="2026-12-06"), "CONNECTED_NO_CALL")
        self.assertEqual(c(connections_added=1), "CONNECTED_NO_CALL")
        self.assertEqual(c(calls_total=5, call_days=1, last_call_day="2026-12-06"), "FIRST_CALL_THEN_SILENCE")
        self.assertEqual(c(calls_total=5, call_days=1, last_call_day="2026-12-09"), "ACTIVE")
        self.assertEqual(c(calls_total=50, call_days=4, last_call_day="2026-12-07"), "LAPSED_ESTABLISHED")
        self.assertEqual(c(signup_day="2026-12-10"), "TOO_EARLY")
        self.assertEqual(c(signup_day="2026-11-20"), "OUT_OF_WINDOW")

    def test_fixture_states(self):
        st = {r["org_id"]: r["stall_state"] for r in sd.detect(T, FIX, CFG)}
        self.assertEqual(st["acct_fx_never"], "NEVER_CONNECTED")
        self.assertEqual(st["acct_fx_connected"], "CONNECTED_NO_CALL")
        self.assertEqual(st["acct_fx_silent"], "FIRST_CALL_THEN_SILENCE")
        self.assertEqual(st["acct_fx_active"], "ACTIVE")
        self.assertEqual(st["acct_fx_lapsed"], "LAPSED_ESTABLISHED")
        self.assertEqual(st["acct_fx_old"], "OUT_OF_WINDOW")
        self.assertEqual(st["acct_fx_today"], "TOO_EARLY")


class Drafts(unittest.TestCase):
    def drafts(self):
        yield nudges.draft({**feat(), "stall_state": "NEVER_CONNECTED"}, CFG)
        yield nudges.draft({**feat(template="seo-audit", template_name="SEO Audit"), "stall_state": "NEVER_CONNECTED"}, CFG)
        yield nudges.draft({**feat(sessions_total=9, first_session_day="2026-12-06"), "stall_state": "CONNECTED_NO_CALL"}, CFG)
        yield nudges.draft({**feat(calls_total=4, call_days=1, last_call_day="2026-12-07", services_used=["apify"]), "stall_state": "FIRST_CALL_THEN_SILENCE"}, CFG)
        yield nudges.draft({**feat(calls_total=4, call_days=1, last_call_day="2026-12-07", providers_connected=["hubspot"]), "stall_state": "FIRST_CALL_THEN_SILENCE"}, CFG)

    def test_config_driven_and_no_address(self):
        for d in self.drafts():
            self.assertIn(CFG["product_name"], d["subject"] + d["body"])
            self.assertTrue(d["cta_url"].startswith(CFG["app_base_url"]))
            self.assertIsNone(re.search(r"[\w.]+@[\w.]+", d["body"]))

    def test_template_param_only_when_known(self):
        a, b = list(self.drafts())[:2]
        self.assertNotIn("template=", a["cta_url"])
        self.assertIn("template=seo-audit", b["cta_url"])

    def test_no_send_code(self):
        for fn in ("run.py", "nudges.py", "stall_detector.py", "config.py"):
            src = (ROOT / "scripts" / fn).read_text()
            for bad in ("smtplib", "requests", "urllib.request", "boto3", "http.client", "subprocess", "socket"):
                self.assertNotIn(bad, src, f"{fn} imports {bad}")


class Queue(unittest.TestCase):
    def q(self, today=T, ledger=(), cap=25):
        return run.build_queue(today, FIX, list(ledger), cap, CFG)

    def test_free_mail_no_contact_and_team_skipped(self):
        cfg = dict(CFG, team_domains=["northwind.example"])
        _, q, sk = run.build_queue(T, FIX, [], 25, cfg)
        why = {s["org_id"]: s["skip"] for s in sk}
        self.assertEqual(why["acct_fx_freemail"], "free_mail_domain")
        self.assertEqual(why["acct_fx_nocontact"], "no_contact_on_profile")
        self.assertEqual(why["acct_fx_never2"], "team_domain")
        self.assertFalse({"acct_fx_freemail", "acct_fx_nocontact", "acct_fx_never2"} & {x["org_id"] for x in q})

    def test_seven_day_ledger(self):
        _, q1, _ = self.q()
        self.assertTrue(q1)
        led = [{"org_id": x["org_id"], "date": T, "status": "queued"} for x in q1]
        _, q2, sk2 = self.q("2026-12-11", led)
        self.assertFalse({x["org_id"] for x in q2} & {x["org_id"] for x in q1})
        self.assertTrue(any(s["skip"] == "ledger_7d" for s in sk2))
        _, _, sk3 = self.q("2026-12-17", led)
        self.assertFalse(any(s["skip"] == "ledger_7d" for s in sk3))

    def test_cap_and_lifetime(self):
        led = [{"org_id": r["org_id"], "date": "2026-11-01", "status": "sent"} for r in sd.detect(T, FIX, CFG) for _ in range(3)]
        self.assertEqual(self.q(ledger=led)[1], [])
        self.assertEqual(len(self.q(cap=3)[1]), 3)

    def test_queue_has_no_address(self):
        for x in self.q()[1]:
            self.assertIsNone(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", json.dumps(x).replace(CFG["reply_to"], "")))
            self.assertFalse(x["sent"])

    def test_cli_writes_outside_skill(self):
        with tempfile.TemporaryDirectory() as td:
            sys.argv = ["run.py", "queue", "--today", T, "--raw", str(FIX), "--out", td, "--ledger", str(Path(td) / "l.jsonl")]
            run.main()
            self.assertTrue((Path(td) / f"queue-{T}.jsonl").exists())
        self.assertFalse(str(config.WORK).startswith(str(ROOT)))


class ReviewFixes(unittest.TestCase):
    def test_two_full_silent_days(self):
        f = feat(signup_day="2026-12-07", calls_total=3, call_days=1, first_call_day="2026-12-08", last_call_day="2026-12-08")
        self.assertEqual(sd.classify(f, "2026-12-10")[0], "ACTIVE")   # only Dec 9 is a full quiet day
        self.assertEqual(sd.classify(f, "2026-12-11")[0], "FIRST_CALL_THEN_SILENCE")

    def test_useful_result_without_call_day(self):
        f = feat(first_useful_result_day="2026-12-06")
        st, _ = sd.classify(f, "2026-12-10")
        self.assertEqual(st, "FIRST_CALL_THEN_SILENCE")
        d = nudges.draft({**f, "stall_state": st}, CFG)
        self.assertIn("Dec 6", d["body"])


if __name__ == "__main__":
    unittest.main()
