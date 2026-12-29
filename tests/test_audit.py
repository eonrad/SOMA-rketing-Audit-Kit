import pathlib
import unittest

import audit
from checks.data_analyzer import (
    analyze_commerce_json,
    analyze_email_csv,
    analyze_ga4_csv,
    analyze_gsc_csv,
)
from checks.site_scanner import parse_robots_txt, scan_html

EXAMPLES = pathlib.Path(__file__).resolve().parent.parent / "examples" / "allbirds"


class TestSomaAuditV2(unittest.TestCase):
    def test_robots_parsing(self):
        res = parse_robots_txt("User-agent: GPTBot\nAllow: /\nUser-agent: PerplexityBot\nDisallow: /\n")
        self.assertEqual(res["GPTBot"], "Allowed (explicit)")
        self.assertEqual(res["PerplexityBot"], "Blocked")

    def test_contradictory_returns_policy_flagged(self):
        html = "<html><head><title>Store</title></head><body><h1>Brand</h1><p>Free returns.</p><footer>ALL SALES FINAL</footer></body></html>"
        out = scan_html("https://brand.example", html, "https://brand.example", 200, 200)
        titles = [f.title for f in out["findings"]]
        self.assertIn("Contradictory returns policy on page", titles)

    def test_csv_and_commerce_analyzers(self):
        ga4, f_ga4 = analyze_ga4_csv(EXAMPLES / "ga4_landing_pages.csv")
        self.assertGreater(ga4["total_sessions"], 100000)
        self.assertTrue(any("bounce" in f.title.lower() for f in f_ga4))

        gsc, f_gsc = analyze_gsc_csv(EXAMPLES / "gsc_queries.csv")
        self.assertGreater(gsc["striking_distance_count"], 0)
        self.assertTrue(len(f_gsc) >= 1)

        email, f_em = analyze_email_csv(EXAMPLES / "email_sms.csv")
        self.assertLess(email["combined_revenue_share_pct"], 20.0)
        self.assertTrue(len(f_em) >= 1)

        comm, f_com = analyze_commerce_json(EXAMPLES / "commerce.json")
        self.assertEqual(comm["aov_usd"], 124)
        self.assertTrue(any("margin" in f.title.lower() for f in f_com))

    def test_demo_builds_15_page_monograph_with_charts_and_sticky_nav(self):
        sample_html = (EXAMPLES / "homepage-snapshot.html").read_text(encoding="utf-8")
        robots = (EXAMPLES / "robots.snapshot.txt").read_text(encoding="utf-8")
        site_res = scan_html("https://www.allbirds.com/", sample_html, "https://www.allbirds.com/", 200, 500, robots, 200)
        report = audit.assemble_report(
            url="https://www.allbirds.com/",
            brand="Allbirds",
            niche="Sustainable DTC Footwear",
            site_result=site_res,
            ga4_path=EXAMPLES / "ga4_landing_pages.csv",
            gsc_path=EXAMPLES / "gsc_queries.csv",
            email_path=EXAMPLES / "email_sms.csv",
            commerce_path=EXAMPLES / "commerce.json",
            demo_mode=True,
        )
        html_doc = audit.render_html(report)
        self.assertIn("Newsreader", html_doc)
        self.assertNotIn("Roboto", html_doc)
        self.assertIn("position: sticky", html_doc)
        self.assertIn("The Soma Digest", html_doc)
        self.assertIn("Page 15 / 15", html_doc)
        self.assertEqual(html_doc.count("<svg "), 4)

    def test_custom_agency_and_non_allbirds_dynamic_copy(self):
        html = "<html><head><title>Roast Co</title></head><body><h1>Fresh Coffee</h1></body></html>"
        site_res = scan_html("https://roast.example", html, "https://roast.example", 200, 320)
        custom_agency = {
            "name": "atelier.",
            "brand_plain": "Atelier",
            "tagline": "Craft & Commerce",
            "etymology": "FIELD STUDY",
            "website": "https://atelier.example",
            "website_display": "atelier.example",
            "email": "hi@atelier.example",
            "location": "New York",
            "study_label": "Diagnostic",
            "digest_title": "The Atelier Digest",
            "digest_kicker": "Plain-English Summary",
            "offer_heading": "Working With Atelier",
            "tiers": [{"option": "Sprint ($2,500)", "scope": "2-week CRO fix", "best_for": "Early DTC brands"}],
        }
        report = audit.assemble_report(
            url="https://roast.example",
            brand="Roast Co",
            niche="Specialty Coffee",
            site_result=site_res,
            agency=custom_agency,
        )
        html_doc = audit.render_html(report)
        self.assertIn("The Atelier Digest", html_doc)
        self.assertIn("atelier.example", html_doc)
        self.assertIn("Powered by", html_doc)
        self.assertNotIn("all-day comfort engineered from natural materials", html_doc)


if __name__ == "__main__":
    unittest.main()
