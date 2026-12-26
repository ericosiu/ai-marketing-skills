"""Unit tests for the allow_patterns handling in security/sanitizer.py. Stdlib only, no network.

All values are made up. They are assembled from parts so repo scanners do not flag this file.
"""

import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "security"))
import sanitizer as s  # noqa: E402

CONFIG = s.load_config()
ALLOW = CONFIG["allow_patterns"]
AT = "@"
REAL = "nobody" + AT + "not-allowed.invalid"
PHONE = "000-" + "000-0000"
KEY = "api_" + "key=" + "FAKE" * 5


def found(line, allow=ALLOW, config=CONFIG):
    hits = s.scan_line(line, 1, *s.compile_patterns(config), "bracket", allow)
    return sorted((f.label, f.match) for f in hits)


class TestAllowIsPerMatch(unittest.TestCase):
    def test_allowed_word_does_not_hide_other_findings(self):
        line = f"ask security{AT}singlegrain.com or {REAL}, {PHONE}, {KEY}"
        self.assertEqual([label for label, _ in found(line)], ["API_KEY", "EMAIL", "PHONE"])

    def test_short_entry_inside_a_longer_match_does_not_hide_it(self):
        self.assertTrue(found("api_" + "key=FAKE" + "0123456789" + "FAKE"))
        self.assertTrue(found("x.security" + AT + "singlegrain.com"))
        self.assertTrue(found("security" + AT + "singlegrain.com.invalid"))

    def test_domain_entry_covers_only_that_email_domain(self):
        self.assertEqual(found("anyone" + AT + "example.com"), [])
        self.assertTrue(found("anyone" + AT + "example.com.invalid"))
        self.assertTrue(found("anyone" + AT + "notexample.com"))
        url = "https://admin:FAKEFAKE" + AT + "example.com"
        self.assertEqual(found(url), [("URL_CREDENTIALS", url)])

    def test_every_configured_entry_still_allows_its_example(self):
        for line in [
            "api_key=ANTHROPIC_API_KEY",
            "api_key = get_anthropic_key_from_env",
            'API_KEY="your-anthropic-api-key"',
            "0123456789",
            "a" + AT + "example.com",
            "a" + AT + "acme.com",
            "a" + AT + "host.com",
            "(555) 000-0000",
            "+1-555-000-0000",
            "123-45-6789",
            "https://user:pass" + AT + "host.com/path",
            "security" + AT + "singlegrain.com",
        ]:
            with self.subTest(line=line):
                self.assertEqual(found(line), [])

    def test_allowed_url_does_not_hide_a_second_one_in_the_same_match(self):
        ok = "https://user:pass" + AT + "host.com/a"
        bad = "https://real:FAKEFAKE" + AT + "not-allowed.invalid"
        for sep in [",", ";", "|", '","']:
            for line in [ok + sep + bad, bad + sep + ok, ok + sep + bad.partition("://")[2]]:
                for allow in [ALLOW, ALLOW + ["https://user:pass" + AT + "host.com"]]:
                    with self.subTest(line=line):
                        self.assertIn("URL_CREDENTIALS", [label for label, _ in found(line, allow)])

    def test_allowed_phrase_longer_than_the_match(self):
        line = "Dr" + ". Fake Person Example"
        config = {"person_blocklist": ["Fake Person"]}
        self.assertEqual(found(line, [line], config), [])
        self.assertTrue(found("Fake Person", [line], config))

    def test_empty_entry_allows_nothing(self):
        self.assertTrue(found(PHONE, [""]))


class TestSanitizeRedactsByPosition(unittest.TestCase):
    def sanitize(self, text, allow=ALLOW, config=CONFIG):
        path = Path(tempfile.mkdtemp()) / "a.txt"
        path.write_text(text)
        s.sanitize_file(path, *s.compile_patterns(config), "bracket", allow)
        return path.read_text()

    def test_redacts_only_unallowed_matches(self):
        ok = "a" + AT + "example.com"
        self.assertEqual(self.sanitize(f"{ok} {REAL}\n"), f"{ok} [EMAIL]\n")

    def test_allowed_copy_of_a_flagged_value_is_left_alone(self):
        config = {"company_blocklist": ["FakeCo"]}
        self.assertEqual(
            self.sanitize("FakeCo docs, FakeCo\n", ["FakeCo docs"], config),
            "FakeCo docs, [COMPANY]\n",
        )

    def test_copy_the_regex_misses_is_redacted_too(self):
        # A letter or digit glued to the value stops the regex, not the redaction.
        key = "sk-" + "FAKE" * 6
        self.assertEqual(self.sanitize(f"{key} x_{key} %3D{key}\n"), "[API_KEY] x_[API_KEY] %3D[API_KEY]\n")
        self.assertEqual(self.sanitize(f"{PHONE} 9{PHONE}\n"), "[PHONE] 9[PHONE]\n")

    def test_several_matches_on_one_line_keep_the_text_between(self):
        self.assertEqual(self.sanitize(f"a {REAL} b {PHONE} c {REAL} d\n"), "a [EMAIL] b [PHONE] c [EMAIL] d\n")

    def test_a_value_repeated_on_a_long_line_does_not_stall(self):
        started = time.monotonic()
        self.assertEqual(self.sanitize(f'"{PHONE}",' * 800 + "\n"), '"[PHONE]",' * 800 + "\n")
        self.assertLess(time.monotonic() - started, 5)

    def test_first_label_wins_when_two_cover_one_span(self):
        config = {"company_blocklist": [PHONE]}
        self.assertEqual(self.sanitize(f"{PHONE}\n", [], config), "[PHONE]\n")

    def test_overlapping_matches_leave_nothing_behind(self):
        config = {"company_blocklist": ["Fake Co", "Co Secret"]}
        self.assertEqual(self.sanitize("a Fake Co Secret b\n", [], config), "a [COMPANY] b\n")
        url = "https://u:FAKEFAKE" + AT + "not-allowed.invalid/x"
        self.assertEqual(self.sanitize(url + "\n"), "[URL_CREDENTIALS]\n")


if __name__ == "__main__":
    unittest.main()
