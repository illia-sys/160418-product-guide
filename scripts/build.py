"""Build deterministic Markdown, static HTML and a self-contained JSON catalog."""
import json
import sys
from html import escape as e
from pathlib import Path

from content import BASE, CHECKED, PUBLISHER, STUDIO, products
from examples import EN, UK, CASES
from languages import NAMES, TEXT, TOOL_COPY, file_for, public, catalog, localized

ROOT = Path(__file__).resolve().parents[1]
TOOLS = {
    "split": ("Check an equal split", "USD with up to two decimal places. No prior reimbursements.",
              [("First adult paid ($)", "240"), ("Second adult paid ($)", "270")]),
    "shares": ("Split expenses by percentage", "Use one agreed split and no prior repayments. The first share rounds to the nearest cent, half up. The second receives the remaining share.",
               [("First adult paid ($)", "90"), ("Second adult paid ($)", "160"), ("First adult’s share (%)", "60")]),
    "ledger": ("Check the room totals", "Use the same units for all three totals. Exclude prior exits from the final count.",
               [("Total entered", "300"), ("Earlier exits", "75"), ("Final amounts", "225")]),
    "energy": ("Estimate input energy", "Assume constant input power. Actual energy stored can be lower.",
               [("Power (kW)", "7"), ("Duration (minutes)", "120")]),
    "gap": ("Check the appointment gap", "Use whole minutes. Allow enough time for cleanup.",
            [("Minutes available", "50"), ("Service duration", "45"), ("Extra time", "10")])
}


def links(p, refs):
    return " · ".join(f'[{p["sources"][ref]["title"]}]({p["sources"][ref]["url"]})' for ref in refs)


def markdown(p, t):
    parts = [f'[{t["all"]}](../README.md)', "# " + p["name"], f'[{p["topic"]}]({p["url"]})', p["summary"], p["access"],
             f'**{t["fit"]}** · {p["good_fit"]}', p["alternative"], links(p, p["sources"]), "## " + t["how"],
             "\n".join(f"{i}. {s}" for i, s in enumerate(p["steps"], 1))]
    for q in p["questions"]:
        parts.extend(["## " + q["question"], q["answer"], f'**{t["example"]}** · {q["example"]}',
                      f'**{t["check"]}** · {q["limit"]}', f'[{t["link"]}]({q["url"]}) · ' + links(p, q["evidence"])])
    parts.append(f'{t["studio"]} [{PUBLISHER}]({STUDIO}) · {t["date"]} {CHECKED} · {t["fiction"]}')
    return "\n\n".join(parts) + "\n"


def readme():
    total = sum(len(p["questions"]) for p in products)
    menu = " · ".join(f"[{label}]({public(code, 'index')})" for code, label in NAMES.items())
    intro = f"""# 160418 product guide

{menu}

[Worked examples]({BASE}examples.html) · [JSON catalog]({BASE}catalog.json)

How six products work, when to use them and where their limits are. This is a first-party reference from [{PUBLISHER}]({STUDIO}). Examples use fictional data. Sources reviewed {CHECKED}.

## Choose a task

| Product | Start here | Access |
| --- | --- | --- |"""
    rows = [f'| [{p["name"]}](products/{p["slug"]}.md) | {p["summary"]} | {p["access"]} |' for p in products]
    more = """
## Work through an example

- [Reconcile expenses across two homes](products/duetnest.md). A $510 month can leave just $15 to reimburse.
- [Check a group’s closing totals](products/balnceo.md). Find a missing five units without collecting anyone’s name.
- [Plan a charging stop](products/voltyshare.md). Distinguish power from energy and a request from a confirmation.
- [Check an appointment gap](products/aveliva.md). Account for preparation and cleanup between visits.
- [Understand TriPeaks](products/postcard-bay.md). Follow the top card through a sequence of moves.
- [Check beta eligibility](products/mydoktor.md). Understand the boundary between preparing a brief and clinical review.

## Questions by product
"""
    for p in products:
        more += f'\n### [{p["name"]}](products/{p["slug"]}.md)\n\n'
        more += "".join(f'- [{q["question"]}]({q["url"]})\n' for q in p["questions"])
    more += f"""
## Localized guides

Each edition has six product articles, the same 48 questions, six worked examples and five local calculators. The languages below refer to this guide. Check the linked product for actual app languages and availability.

""" + "\n".join(f'- [{label}]({public(lang, "index")}) · [Examples]({public(lang, "examples")}) · [JSON]({BASE}{catalog(lang)})' for lang,label in NAMES.items()) + f"""

## Reference data

[Download the catalog](docs/catalog.json) for {total} questions with answers, examples, limitations and evidence. Each question has a stable ID within its product. The evidence keys resolve to that product’s sources. The date is the editorial review date. Actual availability and prices can vary.

To read the static website locally, open [docs/index.html](docs/index.html) from a downloaded copy. Five small calculators run entirely in the browser without transmitting inputs. These are original teaching examples. They make no changes to a real account and do not expose the internal implementation of the apps.

[How to maintain and verify the guide](MAINTAINING.md) · [Citation metadata](CITATION.cff)
"""
    return intro + "\n" + "\n".join(rows) + "\n" + more


def page(lang, slug, title, description, main, tool=False):
    t = TEXT[lang]
    home = file_for(lang, "index")
    url = public(lang, slug)
    alternates = "".join(f'<link rel="alternate" hreflang="{code}" href="{public(code,slug)}">\n' for code in NAMES)
    langs = " ".join(f'<a lang="{code}" hreflang="{code}" href="{file_for(code,slug)}">{name}</a>'
                     if code != lang else f'<strong aria-current="page">{name}</strong>' for code,name in NAMES.items())
    script = '<script src="examples.js" defer></script>' if tool else ''
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; base-uri 'none'; form-action 'none'; connect-src 'none'">
<link rel="canonical" href="{url}">
{alternates}<link rel="alternate" type="application/json" href="{catalog(lang)}" title="{t['catalog']}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<link rel="stylesheet" href="guide.css">
{script}
</head>
<body>
<a class="skip" href="#main">{t['skip']}</a>
<header><nav aria-label="{t['home']}"><a class="brand" href="{home}" aria-label="160418 · {t['home']}">16<span>.</span>04<span>.</span>18</a>
<a class="all" href="{home}">{t['home']}</a><a class="data" href="{catalog(lang)}">JSON ↗</a>
<div class="languages">{langs}</div></nav></header>
<main id="main">{main}</main>
<footer><span>{t['studio']} <a href="{STUDIO}">{PUBLISHER}</a></span><a href="sitemap.xml">{t['sitemap']}</a><span>{t['date']} <time datetime="{CHECKED}">{CHECKED}</time> · {t['fiction']}</span></footer>
</body>
</html>
"""


def index(lang, items):
    t = TEXT[lang]
    rows = []
    for i, p in enumerate(items, 1):
        rows.append(f"""<a class="row" href="{file_for(lang,p['slug'])}"><span class="index">{i:02}</span>
<span><strong>{e(p['name'])}</strong><small>{e(p['category'])}</small></span>
<span class="summary">{e(p['summary'])}</span><span aria-hidden="true" class="arrow">↗</span></a>""")
    main = f"""<section class="hero"><div><p class="eyebrow">{t['count']}</p>
<h1>{t['home']}</h1><p class="lead">{t['lead']}</p>
<a class="examples-link" href="{file_for(lang,'examples')}">{t['explore']} →</a></div>
<a class="feature" href="{file_for(lang,'duetnest')}#split-costs"><span class="eyebrow">{t['example']} / DuetNest</span>
<strong>{t['cost']}<br>{t['settle']}</strong><span>{t['split']} ↗</span></a></section>
<section aria-label="{t['all']}" class="rows">{''.join(rows)}</section>
<p class="note">{t['note']}</p>"""
    return page(lang, "index", "160418 · " + t["home"], t["lead"] + " " + t["count"], main)


def other_languages(lang, slug, anchor):
    return '<div class="translations">' + " ".join(
        f'<a lang="{code}" hreflang="{code}" href="{file_for(code,slug)}#{anchor}">{name}</a>'
        for code, name in NAMES.items() if code != lang) + '</div>'


def examples_page(lang, items):
    by_slug = {p["slug"]: p for p in items}
    t = TEXT[lang]
    menu, blocks = [], []
    for i, (slug, (title, example, limit, step, anchor, key, source)) in enumerate(UK.items()):
        p = by_slug[slug]
        if lang == 'en':
            title, example, limit, step, source = EN[slug]
        elif lang in CASES:
            title, example, limit = CASES[lang][i]
            step, source = t["read"], p["sources"][key]["title"]
        menu.append(f'<li><a href="#{slug}">{e(title)}</a></li>')
        blocks.append(f"""<section class="qa" id="{slug}"><a class="eyebrow" href="#{slug}">{e(p['name'])} #</a>
<h2>{e(title)}</h2><p>{e(example)}</p><p>{e(limit)}</p><div class="sources">
<a href="{file_for(lang,slug)}#{anchor}">{e(step)}</a>
<a href="{e(p['sources'][key]['url'])}">{e(source)} ↗</a></div>{other_languages(lang,"examples",slug)}</section>""")
    main = f"""<article><div class="intro"><p class="eyebrow">160418 / {t['count']}</p>
<h1>{t['examples']}</h1><p class="lead">{t['scope']}</p><p>{t['note']}</p></div>
<div class="layout"><aside><nav aria-label="{t['toc']}"><b>{t['toc']}</b><ol>{''.join(menu)}</ol></nav></aside>
<div class="prose">{''.join(blocks)}<a href="#main">{t['top']} ↑</a></div></div></article>"""
    return page(lang, "examples", t["examples"] + " · 160418", t["explore"] + " · DuetNest, Balnceo, Aveliva, VoltyShare, MyDoktor.ai, Postcard Bay. " + t["fiction"] + ".", main)


def calculator(lang, key):
    t = TEXT[lang]
    label, hint, fields = TOOLS[key]
    if lang != "en":
        label, hint, *names = TOOL_COPY[lang][list(TOOLS).index(key)].split("|")
        fields = list(zip(names, (v for _,v in fields), strict=True))
    inputs = "".join(f'<label>{e(caption)}<input inputmode="decimal" type="text" autocomplete="off" maxlength="14" value="{default}"></label>' for caption, default in fields)
    return f"""<div class="tool" data-example="{key}" hidden>
<h3>{label}</h3><p>{hint}</p><div class="fields">{inputs}</div>
<output aria-live="polite"></output><button type="button">{t['reset']}</button>
<small>{t['local']}</small></div>"""


def article(lang, p):
    t = TEXT[lang]
    slug = p["slug"]

    def cite(key):
        s = p["sources"][key]
        return f'<a href="{e(s["url"])}">{e(s["title"])} ↗</a>'

    contents = ''.join(f'<li><a href="#{q["id"]}">{e(q["question"])}</a></li>' for q in p["questions"])
    steps = ''.join(f'<li>{e(line)}</li>' for line in p["steps"])
    sources = ' '.join(cite(k) for k in p["sources"])
    blocks = []
    slots = {"split-costs":"split", "sixty-forty":"shares", "close":"ledger", "power":"energy", "fit":"gap"}
    for i, q in enumerate(p["questions"], 1):
        refs = " ".join(cite(k) for k in q["evidence"])
        tool = calculator(lang,slots[q["id"]]) if q["id"] in slots else ""
        blocks.append(f"""<section class="qa" id="{q['id']}"><a class="eyebrow" href="#{q['id']}">{t['q']} {i:02} #</a>
<h2>{e(q['question'])}</h2><p>{e(q['answer'])}</p>
<blockquote>{e(q['example'])}</blockquote>{tool}
<p class="limit"><b>{t['check']}</b> · {e(q['limit'])}</p><div class="sources">{refs}</div>
{other_languages(lang,slug,q['id'])}</section>""")
    main = f"""<article><div class="intro"><a class="eyebrow" href="{file_for(lang,'index')}">← {t['all']}</a>
<h1>{e(p['name'])}</h1><p class="lead">{e(p['topic'])}</p><p>{e(p['summary'])}</p><p>{e(p['access'])}</p>
<div class="sources">{sources}</div></div>
<div class="layout"><aside><nav aria-label="{t['toc']}"><b>{t['toc']}</b><ol>{contents}</ol></nav></aside>
<div class="prose"><section><h2>{t['fit']}</h2><p>{e(p['good_fit'])}</p>
<p class="limit">{e(p['alternative'])}</p><h2>{t['how']}</h2><ol>{steps}</ol></section>
{''.join(blocks)}<a href="#main">{t['top']} ↑</a></div></div></article>"""
    return page(lang, slug, p["name"].split(":")[0] + " · " + p["topic"], p["summary"], main,
                p["example_tool"] is not None)


def outputs():
    yield "README.md", readme()
    languages = {code: public(code, "examples") for code in NAMES}
    catalogs = {code: BASE + catalog(code) for code in NAMES}
    urls = []
    for lang,t in TEXT.items():
        entries = localized(lang)
        urls.extend([public(lang,"index"), languages[lang], *(p["url"] for p in entries)])
        yield "docs/" + file_for(lang,"index"), index(lang,entries)
        yield "docs/" + file_for(lang,"examples"), examples_page(lang,entries)
        data = dict(format_version=1, publisher=PUBLISHER, publisher_url=STUDIO, reviewed=CHECKED,
                    language=lang, scope=t["scope"], example_guides=languages, catalogs=catalogs, products=entries)
        yield "docs/" + catalog(lang), json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        for p in entries:
            file = file_for(lang,p["slug"])
            yield "products/" + file.replace(".html",".md"), markdown(p,t)
            yield "docs/" + file, article(lang,p)
    yield "docs/sitemap.xml", ('<?xml version="1.0" encoding="UTF-8"?>\n'
                               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                               + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")


if __name__ == "__main__":
    for name, data in outputs():
        path = ROOT / name
        if "--check" in sys.argv:
            if not path.is_file() or path.read_text(encoding="utf-8") != data:
                sys.exit(f"Out of date: {name}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(data, encoding="utf-8")
    print(f"{len(NAMES)} languages, {len(products)} products, {sum(len(p['questions']) for p in products)} questions per language")
