"""Offline evidence, navigation and privacy checks."""
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs"
DATA = json.loads((SITE / "catalog.json").read_text(encoding="utf-8"))
PRODUCTS = DATA["products"]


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
        self.assertEqual(sum(len(p["questions"]) for p in PRODUCTS), 24)
        for p in PRODUCTS:
            slug = p["slug"]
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
                self.assertIn(row["id"], page.ids)
                self.assertTrue(row["evidence"])
                self.assertTrue(set(row["evidence"]) <= set(p["sources"]))
                for name in ["question","answer","example","limit"]:
                    self.assertIn(row[name], "".join(page.text))
                    self.assertIn(row[name], md)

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
