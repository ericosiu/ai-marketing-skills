import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import snapshot_core as core  # noqa: E402

FX = json.loads((HERE / "fixtures" / "sample_raw.json").read_text())


class TestScoring(unittest.TestCase):
    def test_ai_gap_formula(self):
        # 6 of 10 missing -> 36; own share 0.10 -> 12.5; flag -> 15; total 63.5
        self.assertEqual(core.ai_visibility_gap(6, 0.10, True, 10), 63.5)
        self.assertEqual(core.ai_visibility_gap(0, 0.5, False, 10), 0.0)
        self.assertEqual(core.ai_visibility_gap(10, 0.0, True, 10), 100.0)

    def test_ad_gap_formula(self):
        # prospect 5 vs comps [50, 0, 0]: sov 5/55 -> (1-0.0909)*70 = 63.6; multiple 10 -> capped 30 -> 93.6
        self.assertEqual(core.ad_volume_gap(5, [50, 0, 0]), 93.6)
        self.assertIsNone(core.ad_volume_gap(0, [0, 0, 0]))
        self.assertEqual(core.competitor_multiple(0, [40, 2]), 40.0)

    def test_combined(self):
        self.assertEqual(core.combined_gap_score(60, None), 60)
        self.assertEqual(core.combined_gap_score(60, 40), 50)

    def test_gate_fail_closed(self):
        g = core.draft_gate(crm_clear=False, ai_calls_ok=10, combined=90, unbranded_prompts_missing=4,
                            own_citation_share=0, competitor_took_slot=True, stale_exec=True,
                            multiple=10, top_competitor_live=50)
        self.assertFalse(g["draft"])
        self.assertEqual(g["reason"], "crm_gate_blocked")

    def test_gate_retry_and_no_gap(self):
        base = dict(crm_clear=True, combined=10, unbranded_prompts_missing=0, own_citation_share=0.5,
                    competitor_took_slot=False, stale_exec=False, multiple=1, top_competitor_live=3)
        self.assertEqual(core.draft_gate(ai_calls_ok=7, **base)["reason"], "retry_needed")
        self.assertEqual(core.draft_gate(ai_calls_ok=10, **base)["reason"], "no_gap")
        base["multiple"], base["top_competitor_live"] = 2.5, 12
        self.assertTrue(core.draft_gate(ai_calls_ok=10, **base)["draft"])

    def test_fixture_end_to_end(self):
        comps = core.extract_competitors(FX["answers"], FX["domain"], n=3)
        self.assertEqual([c["domain"] for c in comps],
                         ["northwindlaw.example", "contosopartners.example", "fabrikamcounsel.example"])
        s = core.assemble(FX["company"], FX["domain"], FX["answers"], comps, FX["ad_counts"], crm_clear=True)
        v = s["visibility"]
        self.assertEqual(v["ai_calls_ok"], 9)
        self.assertEqual(v["answers_with_brand"], 2)
        self.assertEqual(s["prospect_live_ads"], 5)
        self.assertEqual(s["top_competitor"], "Northwind Law")
        self.assertEqual(s["top_competitor_live_ads"], 50)
        self.assertTrue(s["gate"]["draft"])
        note = core.founder_note(s, "Jane")
        self.assertEqual(len(note.splitlines()), 4)
        self.assertTrue(note.startswith("Hi Jane, Northwind Law is running 50 live ads"))
        md = core.render_markdown(s, "2026-01-01")
        self.assertIn("unverified", md)  # failed Google lookup is shown, never guessed
        self.assertIn(core.METHOD_NOTE, md)


if __name__ == "__main__":
    unittest.main()
