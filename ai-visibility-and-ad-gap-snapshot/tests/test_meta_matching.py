import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import snapshot_core as core  # noqa: E402


class TestMatching(unittest.TestCase):
    def test_meta_keeps_name_or_link_match_only(self):
        rows = [
            {"page_name": "Acme Legal"},
            {"page_name": "Acme Legal LLP"},
            {"page_name": "Acme Hardware Supplies Worldwide"},
            {"page_name": "Some Influencer", "snapshot": {"link_url": "https://www.acmelegal.example.com/offer"}},
            {"page_name": "Unrelated Page"},
        ]
        kept = core.meta_rows_for(rows, "Acme Legal", "acmelegal.example.com")
        self.assertEqual(len(kept), 3)

    def test_linkedin_exact_advertiser(self):
        res = {"ads": [{"advertiser": "Acme Legal, LLP"}, {"advertiser": "Acme Legal Recruiting Group Intl"},
                       {"advertiser": "acme legal"}], "isLastPage": True}
        self.assertEqual(core.linkedin_count(res, "Acme Legal"), (2, ""))
        self.assertEqual(core.linkedin_count(None, "Acme Legal")[0], None)

    def test_google_unique_live(self):
        now = datetime(2026, 1, 10, tzinfo=timezone.utc)
        ads = [{"creativeId": "a", "lastShown": "2026-01-09T00:00:00Z"},
               {"creativeId": "a", "lastShown": "2026-01-09T00:00:00Z"},
               {"creativeId": "b", "lastShown": "2025-12-01T00:00:00Z"},
               {"creativeId": "c", "lastShown": "2026-01-05"}]
        self.assertEqual(core.google_live_count(ads, now), 2)

    def test_root_domain(self):
        self.assertEqual(core.root_domain("https://www.blog.acme.co.uk/x"), "acme.co.uk")
        self.assertEqual(core.root_domain("acmelegal.example.com"), "example.com")


if __name__ == "__main__":
    unittest.main()
