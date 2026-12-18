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
CODES = ["en", "uk", "pl", "de", "es"]


def page_name(code, slug):
    if slug == "examples" and code == "uk":
        return "uk.html"
    return ("" if code == "en" else code + "-") + slug + ".html"


def canonical(code,slug):
    filename = page_name(code,slug)
    return BASE + ("" if filename == "index.html" else filename)


PRODUCTS = DATA["products"]
TOOLS = {
    "duetnest": "child-expense-calculator", "balnceo": "session-ledger-check",
    "voltyshare": "ev-charging-time-calculator", "aveliva": "appointment-planner",
    "postcard-bay": "tripeaks-practice", "mydoktor": "doctor-visit-checklist",
    "calendar": "co-parenting-calendar",
}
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
    def test_google_ownership_proof_only_on_canonical_homepage(self):
        for path in SITE.glob("*.html"):
            html = path.read_text(encoding="utf-8")
            self.assertEqual(html.count("google-site-verification"), int(path.name == "index.html"))
            if path.name == "index.html":
                head = html.split("<head>", 1)[1].split("</head>", 1)[0]
                self.assertRegex(head, r'<meta name="google-site-verification" content="[A-Za-z0-9_-]{43}" />')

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
        variants = {canonical(c,slug): (c,slug) for c in CODES
                    for slug in ("index", "examples", *(p["slug"] for p in PRODUCTS))}
        expected = set(variants)
        self.assertEqual(len(expected),40)
        extra = {canonical(c,slug): (c,slug) for c in CODES for slug in TOOLS.values()}
        self.assertEqual(len(extra),35)
        self.assertTrue(expected.isdisjoint(extra))
        variants.update(extra)
        expected.update(extra)
        composers = {canonical(c,"pickup-time-message"): (c,"pickup-time-message") for c in CODES}
        self.assertEqual(len(composers),5)
        self.assertTrue(expected.isdisjoint(composers))
        variants.update(composers)
        expected.update(composers)
        self.assertEqual(len(expected),80)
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
            code,slug = variants[url]
            self.assertIn(f'<html lang="{code}">', html)
            self.assertEqual(html.count('<link rel="alternate" hreflang='),5)
            for alternate in CODES:
                self.assertIn(f'<link rel="alternate" hreflang="{alternate}" href="{canonical(alternate,slug)}">',html)
                if alternate != code:
                    self.assertIn(page_name(alternate,slug),Page(path).links)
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
        guides = {c: canonical(c,"examples") for c in CODES}
        self.assertEqual(DATA["example_guides"], guides)
        for lang in CODES:
            path = SITE / guides[lang].removeprefix(BASE)
            page, html = Page(path), path.read_text(encoding="utf-8")
            self.assertEqual(html.count('<link rel="alternate" hreflang='), 5)
            for code, url in guides.items():
                self.assertIn(f'<link rel="alternate" hreflang="{code}" href="{url}">', html)
            for p in PRODUCTS:
                self.assertEqual(page.ids.count(p["slug"]), 1)
                self.assertIn(p["name"], "".join(page.text))
                for other in CODES:
                    if other != lang:
                        self.assertIn(guides[other].removeprefix(BASE) + "#" + p["slug"], page.links)
                self.assertTrue(any(link.startswith(page_name(lang,p["slug"]) + "#") for link in page.links))
            self.assertIn("510", html)
        self.assertIn("examples.html", Page(SITE / "index.html").links)

    def test_every_translated_answer_and_link(self):
        for c in CODES:
            path = DATA["catalogs"][c].removeprefix(BASE)
            data = json.loads((SITE / path).read_text(encoding="utf-8"))
            self.assertEqual(data["language"],c)
            self.assertEqual(data["example_guides"],DATA["example_guides"])
            self.assertEqual(data["catalogs"],DATA["catalogs"])
            landing = Page(SITE / page_name(c,"index")).links
            self.assertIn(path,landing)
            self.assertIn(page_name(c,"examples"),landing)
            for orig,p in zip(PRODUCTS,data["products"],strict=True):
                slug = orig["slug"]
                name = page_name(c,slug)
                self.assertIn(name,landing)
                self.assertEqual(p["url"],BASE + name)
                self.assertEqual(len(orig["steps"]),len(p["steps"]))
                self.assertEqual(list(p["sources"]),list(orig["sources"]))
                for k,source in p["sources"].items():
                    self.assertEqual(source["url"], orig["sources"][k]["url"])
                page = Page(SITE / name)
                self.assertEqual(len(page.ids),len(set(page.ids)))
                self.assertEqual("script" in page.tags,bool(p["example_tool"]))
                text = "".join(page.text)
                md = (ROOT / "products" / name.replace(".html",".md")).read_text(encoding="utf-8")
                for q,old in zip(p["questions"],orig["questions"],strict=True):
                    self.assertEqual(old["id"],q["id"])
                    self.assertIn(q["id"],page.ids)
                    self.assertEqual(q["evidence"],old["evidence"])
                    self.assertEqual(q["url"],p["url"]+"#"+q["id"])
                    self.assertIn(q["url"],md)
                    for field in ["question","answer","example","limit"]:
                        self.assertIn(q[field],text)
                        self.assertIn(q[field],md)
                        if c != "en":
                            self.assertNotEqual(q[field],old[field])
                    for other in CODES:
                        if c != other:
                            self.assertIn(page_name(other,slug)+"#"+q["id"],page.links)

    def test_links_and_boundaries(self):
        assets = {p.resolve(): Page(p).ids for p in SITE.glob("*.html")}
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
                    self.assertIn(parts.fragment, assets[dest])
        for p in PRODUCTS:
            self.assertIn(p["slug"] + ".html", Page(SITE / "index.html").links)

    def test_worksheet_parity_and_paths(self):
        for lang in CODES:
            data = json.loads((SITE / DATA["catalogs"][lang].removeprefix(BASE)).read_text(encoding="utf-8"))
            for p, orig in zip(data["products"], PRODUCTS, strict=True):
                key, w = p["slug"], p["worksheets"][0]
                expected = 2 if key == "duetnest" else 1
                self.assertEqual(len(p["worksheets"]),expected)
                name = page_name(lang,TOOLS[key])
                html = (SITE / name).read_text(encoding="utf-8")
                page = Page(SITE / name)
                self.assertEqual(w["url"],BASE + name)
                self.assertEqual(len(page.ids),len(set(page.ids)))
                self.assertIn('data-practice="' + key + '" hidden',html)
                self.assertIn("noscript",page.tags)
                self.assertIn("practice.js",page.links)
                self.assertIn(p["sources"][w["source"]]["url"],page.links)
                self.assertIn(w["related"].removeprefix(BASE),page.links)
                for slug in ("index", "examples", key):
                    self.assertIn(name,Page(SITE / page_name(lang,slug)).links)
                md = (ROOT / "products" / page_name(lang,key).replace(".html",".md")).read_text(encoding="utf-8")
                self.assertIn(w["url"],md)
                for field in ["title","description","instructions","example","limit","action"]:
                    self.assertIn(w[field],"".join(page.text))
                    self.assertIn(w[field],md)
                    if lang != "en":
                        self.assertNotEqual(w[field],orig["worksheets"][0][field])
                if key == "mydoktor":
                    self.assertEqual(html.count('type="checkbox"'),5)
                    self.assertEqual(page.tags.count("input"),5)
                    self.assertNotIn('for men',p["summary"])
                if key == "postcard-bay":
                    self.assertEqual(html.count("data-rank"),4)
                if key == "duetnest":
                    calendar = p["worksheets"][1]
                    url = page_name(lang,TOOLS["calendar"])
                    self.assertEqual(calendar["url"],BASE + url)
                    self.assertIn(calendar["url"],md)
                    cal = Page(SITE / url)
                    self.assertIn(calendar["example"],"".join(cal.text))
                    self.assertIn(p["sources"][calendar["source"]]["url"],cal.links)
                    self.assertIn("practice.js",cal.links)
                    for slug in ("index","examples",key,TOOLS[key]):
                        self.assertIn(url,Page(SITE / page_name(lang,slug)).links)
                    self.assertIn(name,cal.links)
                    calendar_html = (SITE / url).read_text(encoding="utf-8")
                    self.assertEqual(calendar_html.count("data-night "),14)
                    self.assertEqual(calendar_html.count("data-pattern="),3)

    def test_copy_is_canonical_and_outbound_labels_are_static(self):
        checked = 0
        for lang in CODES:
            data = json.loads((SITE / DATA["catalogs"][lang].removeprefix(BASE)).read_text(encoding="utf-8"))
            for product in data["products"]:
                for w in product["worksheets"]:
                    file = SITE / w["url"].removeprefix(BASE)
                    raw = file.read_text(encoding="utf-8")
                    share = raw.split('<div class="share-example">',1)[1].split("</div>",1)[0]
                    self.assertEqual(re.findall(r'href="([^"]+)"',share),[w["url"]])
                    self.assertNotIn("?",w["url"])
                    self.assertNotIn("#",w["url"])
                    self.assertEqual(share.count("data-copy"),1)
                    url = product["sources"][w["source"]]["url"]
                    with_label = w["key"] not in {"calendar","mydoktor"}
                    expected = url + ("?utm_source=160418_guide&utm_medium=referral" if with_label else "")
                    links = Page(file).links
                    self.assertIn(expected, links)
                    self.assertIn(url, links)
                    self.assertEqual([v for v in links if "utm_" in v], [expected] if with_label else [])
                    self.assertEqual(raw.count('class="next-step"'),1)
                    checked += 1
        self.assertEqual(checked,35)

    def test_result_store_choices_are_static_and_match_the_exercise(self):
        apple = "https://apps.apple.com/app/id"
        play = "https://play.google.com/store/apps/details?id="
        for lang, country in zip(CODES, ["ua", "ua", "pl", "de", "es"], strict=True):
            expected = {
                "duetnest": (apple + "6783102190", "app.duetnest.mobile"),
                "calendar": (apple + "6783102190?ppid=f3d99180-41ef-4062-9573-8cb3dd4e76d3",
                             "app.duetnest.mobile"),
                "postcard-bay": (apple + "6826411838" + (
                    "?ppid=5a74961f-a9cd-41a3-b6ee-080104b8b09f" if lang == "en" else ""),
                    "com.postcardbay.solitaire&listing=one-move"),
                "balnceo": (apple + "6784598279", "com.balnceo.app&listing=home-game-hosts"),
                "voltyshare": (f"https://apps.apple.com/{country}/app/id6784975244", "com.voltyshare.app"),
            }
            for key, slug in TOOLS.items():
                path = SITE / page_name(lang, slug)
                raw = path.read_text(encoding="utf-8")
                if key not in expected:
                    self.assertNotIn("store-choices", raw)
                    self.assertFalse(any(urlsplit(link).hostname in {"play.google.com", "apps.apple.com"}
                                         for link in Page(path).links))
                    continue
                self.assertEqual(raw.count('class="store-choices"'), 1)
                block = raw.split("</output>", 1)[1].split('<div class="share-example">', 1)[0]
                self.assertIn('class="store-choices"', block)
                ios, package = expected[key]
                self.assertEqual(re.findall(r'<a rel="noreferrer" href="([^"]+)"', block),
                                 [ios, play + package.replace("&", "&amp;")])
                self.assertEqual(block.count("<a "), 2)
                if key == "calendar":
                    self.assertIn(f'class="primary" href="{page_name(lang, "pickup-time-message")}"', raw)
                if key == "balnceo":
                    self.assertRegex(block, r"18\+|18 Jahren|18 años")
                if key == "voltyshare":
                    self.assertIn("App Store · " + country.upper(), block)

    def test_localized_card_links_and_assets(self):
        files = set()
        copy = json.loads((ROOT / "scripts/cards.json").read_text(encoding="utf-8"))
        for lang in CODES:
            for slug in TOOLS.values():
                page = SITE / page_name(lang, slug)
                markup = page.read_text(encoding="utf-8")
                card = "cards/" + page.stem + ".png"
                files.add(card)
                self.assertEqual(markup.count('<meta property="og:image"'), 1)
                self.assertIn(f'<meta property="og:image" content="{BASE}{card}">', markup)
                self.assertIn(f'<a class="card-link" href="{card}" download>{copy[lang][0]}</a>', markup)
                blob = (SITE / card).read_bytes()
                self.assertEqual(blob[:8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual(int.from_bytes(blob[16:20], "big"), 1200)
                self.assertEqual(int.from_bytes(blob[20:24], "big"), 630)
                self.assertLess(len(blob), 250_000)
        self.assertEqual(len(files), 35)
        self.assertEqual({p.relative_to(SITE).as_posix() for p in (SITE / "cards").glob("*")}, files)

    def test_pickup_composer(self):
        for code in CODES:
            name = page_name(code, "pickup-time-message")
            page = Page(SITE / name)
            self.assertEqual(len(page.ids), len(set(page.ids)))
            self.assertTrue({"composer","before","after","day","me","them","message","copy","reset","warn"} <= set(page.ids))
            self.assertIn("noscript",page.tags)
            self.assertIn("pickup.js",page.links)
            self.assertEqual(page.tags.count("input"),3)
            self.assertEqual({link for link in page.links if "apps.apple.com" in link or "play.google.com" in link}, {
                "https://apps.apple.com/app/id6783102190?ppid=f3d99180-41ef-4062-9573-8cb3dd4e76d3",
                "https://play.google.com/store/apps/details?id=app.duetnest.mobile"})
            for slug in ["duetnest", "index", "co-parenting-calendar"]:
                self.assertIn(name,Page(SITE / page_name(code,slug)).links)
            self.assertIn(BASE + name,(ROOT / "products" / page_name(code,"duetnest").replace(".html",".md")).read_text())
        js = (SITE / "pickup.js").read_text(encoding="utf-8")
        self.assertNotRegex(js, r"fetch\(|sendBeacon|XMLHttpRequest|WebSocket|[sS]torage|document\.cookie|innerHTML|indexedDB|location\.|\.src\s*=|\.href|clipboard\.read")
        self.assertEqual(js.count("clipboard.writeText(text)"),1)
        self.assertIn("const text = message.textContent",js)

    def test_no_sending_or_tracking_in_examples(self):
        script = (SITE / "examples.js").read_text(encoding="utf-8")
        self.assertNotRegex(script, r"fetch\(|sendBeacon|XMLHttpRequest|WebSocket|localStorage|document\.cookie|innerHTML")
        practice = (SITE / "practice.js").read_text(encoding="utf-8")
        self.assertEqual(practice.count("clipboard.writeText(link.href)"),1)
        self.assertNotRegex(practice, r"clipboard\.read|window\.open|navigator\.share|document\.URL")
        self.assertNotRegex(practice, r"fetch\(|sendBeacon|XMLHttpRequest|WebSocket|[sS]torage|document\.cookie|innerHTML|indexedDB|location\.|\.src\s*=")
        for path in SITE.glob("*.html"):
            self.assertFalse({"iframe","form","img"} & set(Page(path).tags))


if __name__ == "__main__":
    unittest.main()
