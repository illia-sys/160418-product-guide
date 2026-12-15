"""Offline evidence, navigation and privacy checks."""
import json
import re
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs"
DATA = json.loads((SITE / "catalog.json").read_text(encoding="utf-8"))
PRODUCTS = DATA["products"]
BASE = "https://illia-sys.github.io/160418-product-guide/"
ORIGINAL = {
    "duetnest": "split-costs different-shares partial-repayment one-subscription private-entries report handover",
    "balnceo": "close room-size personal-or-room money",
    "voltyshare": "directory request power host-listing",
    "aveliva": "booking-link fit return availability",
    "postcard-bay": "move offline purchase",
    "mydoktor": "beta review"
}


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links, self.ids, self.tags, self.text = [], [], [], []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        tags = dict(attrs)
        self.tags.append(tag)
        if "id" in tags:
            self.ids.append(tags["id"])
        for key in ["href", "src"]:
            if key in tags:
                self.links.append(tags[key])

    def handle_data(self, data):
        self.text.append(data)


class GuideChecks(unittest.TestCase):
    def test_sources_and_answer_parity(self):
        self.assertEqual(len({p["slug"] for p in PRODUCTS}), 6)
        self.assertEqual(sum(len(p["questions"]) for p in PRODUCTS), 48)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for p in PRODUCTS:
            slug = p["slug"]
            self.assertEqual(p["url"], BASE + slug + ".html")
            self.assertTrue(set(ORIGINAL[slug].split()) <= {q["id"] for q in p["questions"]})
            page = Page(SITE / (slug + ".html"))
            md = (ROOT / "products" / (slug + ".md")).read_text(encoding="utf-8")
            self.assertEqual(len(page.ids), len(set(page.ids)))
            self.assertEqual(page.tags.count("h1"), 1)
            self.assertEqual(page.tags.count("main"), 1)
            self.assertEqual("script" in page.tags, bool(p["example_tool"]))
            for source in p["sources"].values():
                self.assertEqual(source["checked"], DATA["reviewed"])
                self.assertIn(source["url"], page.links)
                self.assertIn(source["url"], md)
                self.assertTrue(source["url"].startswith("https://"))
            for row in p["questions"]:
                self.assertEqual(row["url"], p["url"] + "#" + row["id"])
                self.assertIn("](" + row["url"] + ")", readme)
                self.assertIn("](" + row["url"] + ")", md)
                self.assertIn(row["id"], page.ids)
                self.assertTrue(row["evidence"])
                self.assertTrue(set(row["evidence"]) <= set(p["sources"]))
                for name in ["question","answer","example","limit"]:
                    self.assertIn(row[name], "".join(page.text))
                    self.assertIn(row[name], md)

    def test_published_urls_and_local_navigation(self):
        expected = {BASE, BASE + "examples.html", BASE + "uk.html", *(p["url"] for p in PRODUCTS)}
        urls = ET.parse(SITE / "sitemap.xml").findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
        self.assertCountEqual([x.text for x in urls], expected)
        titles, descriptions = set(), set()
        self.assertEqual(len(list(SITE.glob("*.html"))), len(expected))
        for url in expected:
            path = SITE / (url.removeprefix(BASE) or "index.html")
            html = path.read_text(encoding="utf-8")
            self.assertEqual(html.count('rel="canonical"'), 1)
            self.assertIn(f'<link rel="canonical" href="{url}">', html)
            self.assertIn('content="no-referrer"', html)
            self.assertIn("connect-src 'none'", html)
            self.assertIn("form-action 'none'", html)
            self.assertIn('<html lang="uk">' if path.name == "uk.html" else '<html lang="en">', html)
            self.assertEqual(Page(path).tags.count("h1"), 1)
            titles.add(re.search(r"<title>(.+?)</title>", html)[1])
            descriptions.add(re.search(r'<meta name="description" content="([^"]+)">', html)[1])
        self.assertEqual(len(titles), len(expected))
        self.assertEqual(len(descriptions), len(expected))
        self.assertIn('data-example="shares"', (SITE / "duetnest.html").read_text(encoding="utf-8"))
        uk = Page(SITE / "uk.html")
        for p in PRODUCTS:
            self.assertIn(p["slug"], uk.ids)
            self.assertIn(p["name"], "".join(uk.text))

    def test_parallel_examples(self):
        guides = {"en": BASE + "examples.html", "uk": BASE + "uk.html"}
        self.assertEqual(DATA["example_guides"], guides)
        for lang, other in [("en", "uk"), ("uk", "en")]:
            path = SITE / guides[lang].removeprefix(BASE)
            page, html = Page(path), path.read_text(encoding="utf-8")
            self.assertEqual(html.count("hreflang="), 2)
            for code, url in guides.items():
                self.assertIn(f'<link rel="alternate" hreflang="{code}" href="{url}">', html)
            for p in PRODUCTS:
                self.assertEqual(page.ids.count(p["slug"]), 1)
                self.assertIn(p["name"], "".join(page.text))
                self.assertIn(guides[other].removeprefix(BASE) + "#" + p["slug"], page.links)
                self.assertTrue(any(link.startswith(p["slug"] + ".html#") for link in page.links))
            self.assertIn("510", html)
        self.assertIn("examples.html", Page(SITE / "index.html").links)

    def test_links_and_boundaries(self):
        for path in [*SITE.glob("*.html"), *ROOT.rglob("*.md")]:
            if path.suffix == ".html":
                targets = Page(path).links
            else:
                targets = re.findall(r'\]\(([^)]+)\)', path.read_text(encoding="utf-8"))
            for target in targets:
                parts = urlsplit(target)
                if parts.scheme:
                    self.assertEqual(parts.scheme,"https")
                    self.assertFalse(parts.username)
                    continue
                dest = (path.parent / parts.path).resolve() if parts.path else path
                self.assertTrue(dest.is_relative_to(ROOT) and dest.is_file(), target)
                if parts.fragment:
                    self.assertIn(parts.fragment, Page(dest).ids)
        for p in PRODUCTS:
            self.assertIn(p["slug"] + ".html", Page(SITE / "index.html").links)

    def test_no_sending_or_tracking_in_examples(self):
        script = (SITE / "examples.js").read_text(encoding="utf-8")
        self.assertNotRegex(script, r"fetch\(|sendBeacon|XMLHttpRequest|WebSocket|localStorage|document\.cookie|innerHTML")
        for path in SITE.glob("*.html"):
            self.assertFalse({"iframe","form","img"} & set(Page(path).tags))


if __name__ == "__main__":
    unittest.main()
