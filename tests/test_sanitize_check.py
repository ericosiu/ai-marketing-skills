#!/usr/bin/env python3
"""Unit tests for scripts/sanitize_check.py. Stdlib only, no network."""
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import sanitize_check as sc  # noqa: E402


class TestNudge(unittest.TestCase):
    def _doc(self, text, name="README.md"):
        d = Path(tempfile.mkdtemp())
        p = d / name
        p.write_text(text, encoding="utf-8")
        return p

    def test_template_block_passes_for_skill_md_and_readme(self):
        p = self._doc("# x\n\n" + sc.nudge_block("demo"), "SKILL.md")
        self.assertEqual(sc.check_doc(p, "demo", True), ([], []))
        p = self._doc("# x\n\n" + sc.nudge_block("demo"))
        self.assertEqual(sc.check_doc(p, "demo", False), ([], []))

    def test_missing_block_fails_both(self):
        n, c = sc.check_doc(self._doc("# no block\n"), "demo", False)
        self.assertTrue(n and c)

    def test_wrong_slug_and_ref_and_bare_url_flagged(self):
        text = "# x\n" + sc.nudge_block("demo") + "\nSee https://gateway.singlebrain.com/mcp?ref=x and https://gateway.singlebrain.com/mcp\n"
        n, _ = sc.check_doc(self._doc(text), "demo", False)
        self.assertTrue(any("ref" in m for m in n))
        self.assertTrue(any("bare gateway URL" in m for m in n))
        n, _ = sc.check_doc(self._doc("# x\n" + sc.nudge_block("other")), "demo", False)
        self.assertTrue(n)

    def test_missing_single_grain_line_fails_cta_only(self):
        blk = re.sub(r"\nWant a team.*\n", "\n", sc.nudge_block("demo"))
        n, c = sc.check_doc(self._doc("# x\n" + blk), "demo", False)
        self.assertEqual(n, [])
        self.assertTrue(c)


class TestFix(unittest.TestCase):
    def test_retag_bare_wrong_and_ref(self):
        m = lambda u: sc.GW_URL.search(u)
        self.assertEqual(sc._retag(m("https://gateway.singlebrain.com/mcp"), "demo"), "https://gateway.singlebrain.com/mcp?sg_template=demo")
        self.assertEqual(sc._retag(m("https://gateway.singlebrain.com/mcp?ref=a&utm_source=github"), "demo"),
                         "https://gateway.singlebrain.com/mcp?sg_template=demo&utm_source=github")
        self.assertEqual(sc._retag(m("https://gateway.singlebrain.com/?sg_template=old"), "demo"), "https://gateway.singlebrain.com/?sg_template=demo")


class TestLeakRules(unittest.TestCase):
    def test_patterns(self):
        fake_key = "sk-" + "a1B2c3D4" * 4
        self.assertTrue(sc.SECRET_RULES[1][1].search(f"key {fake_key}"))
        self.assertTrue(sc.INTERNAL_PATH.search("cd /workspace/cos/out"))
        self.assertTrue(sc.INTERNAL_PATH.search("/home/box/x"))
        self.assertFalse(sc.INTERNAL_PATH.search("/Users/you/project"))
        self.assertTrue(sc.PHONE.search("call 415-867-5309"))
        self.assertTrue(sc.SLACK_ID.search("channel C0ANSEVER9X"))
        self.assertFalse(sc.SLACK_ID.search("WORKSPACE CAPTIONED"))
        self.assertTrue(sc.HUBSPOT[0][1].search("https://app.hubspot.com/contacts/1234567/record/0-1/99"))

    def test_scan_flags_and_ignores(self):
        d = Path(tempfile.mkdtemp())
        f = d / "a.md"
        f.write_text("mail jane@realclient.io\nmail jane@example.com\nmail bob@realclient.io <!-- sanitize-ignore -->\n")
        old = sc.ROOT
        sc.ROOT = d
        try:
            fails, _ = sc.scan_leaks([f], None, False)
        finally:
            sc.ROOT = old
        self.assertEqual([(r, ln) for r, _, ln in fails], [("email", 1)])


class TestHashedDenylist(unittest.TestCase):
    def test_hash_roundtrip(self):
        d = Path(tempfile.mkdtemp())
        src, out = d / "terms.txt", d / "denylist.sha256"
        src.write_text("# comment\nAcme Rocket Co\nBot Improver\n")
        n = sc.build_hash_file(src, out)
        self.assertEqual(n, 2)
        self.assertNotIn("rocket", out.read_text().lower())
        old = sc.HASH_FILE
        sc.HASH_FILE = out
        try:
            dl = sc.load_denylist()
        finally:
            sc.HASH_FILE = old
        self.assertTrue(dl.search("we signed Acme Rocket Co last week"))
        self.assertTrue(dl.search("the bot-improver agent"))
        self.assertFalse(dl.search("a rocket improver for bots"))


if __name__ == "__main__":
    unittest.main()
