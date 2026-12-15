"""Build deterministic Markdown, static HTML and a self-contained JSON catalog."""
import json
import sys
from html import escape as e
from pathlib import Path

from content import BASE, CHECKED, PUBLISHER, STUDIO, products
from examples import EN, UK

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


def markdown(p):
    title = p["name"]
    parts = ["[All products](../README.md)", f"# {title}", f'[{p["topic"]}]({p["url"]})', p["summary"], p["access"],
             f'**A good fit** · {p["good_fit"]}', f'**Consider another option** · {p["alternative"]}',
             links(p, p["sources"]), "## How it works",
             "\n".join(f"{i}. {s}" for i, s in enumerate(p["steps"], 1))]
    for q in p["questions"]:
        parts.extend(["## " + q["question"], q["answer"], "**Example** · " + q["example"],
                      "**Check first** · " + q["limit"], f'[Link to answer]({q["url"]}) · ' + links(p, q["evidence"])])
    parts.append(f"First-party product guide from [{PUBLISHER}]({STUDIO}). Sources reviewed {CHECKED}. Examples use fictional data.")
    return "\n\n".join(parts) + "\n"


def readme():
    total = sum(len(p["questions"]) for p in products)
    intro = f"""# 160418 product guide

[Open the guide]({BASE}) · [Examples in English]({BASE}examples.html) · [Приклади українською]({BASE}uk.html) · [JSON catalog]({BASE}catalog.json)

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
## Reference data

[Download the catalog](docs/catalog.json) for {total} questions with answers, examples, limitations and evidence. Each question has a stable ID within its product. The evidence keys resolve to that product’s sources. The date is the editorial review date. Actual availability and prices can vary.

To read the static website locally, open [docs/index.html](docs/index.html) from a downloaded copy. Five small calculators run entirely in the browser without transmitting inputs. These are original teaching examples. They make no changes to a real account and do not expose the internal implementation of the apps.

[How to maintain and verify the guide](MAINTAINING.md) · [Citation metadata](CITATION.cff)
"""
    return intro + "\n" + "\n".join(rows) + "\n" + more


def page(title, description, main, tool=False, slug="", uk=False):
    scripts = '<script src="examples.js" defer></script>' if tool else ''
    url = BASE + (slug + '.html' if slug else '')
    language = 'uk' if uk else 'en'
    paired = slug in ('examples', 'uk')
    alternatives = (f'<link rel="alternate" hreflang="en" href="{BASE}examples.html">\n'
                    f'<link rel="alternate" hreflang="uk" href="{BASE}uk.html">\n') if paired else ''
    target = 'uk.html' + ('#' + slug if slug and not paired else '')
    switch = ('<a href="examples.html" lang="en">English</a>' if uk else
              f'<a href="{target}" lang="uk">Українською</a>')
    skip, home, label, by, reviewed, examples = (
        ('До змісту', 'Продукти', 'Навігація', 'Довідник від', 'Перевірено', 'Вигадані приклади') if uk else
        ('Skip to content', 'Product guide', 'Guide', 'First-party guide by', 'Reviewed', 'Fictional examples'))
    return f"""<!doctype html>
<html lang="{language}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; base-uri 'none'; form-action 'none'; connect-src 'none'">
<link rel="canonical" href="{url}">
{alternatives}<link rel="alternate" type="application/json" href="catalog.json" title="160418 product catalog">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<link rel="stylesheet" href="guide.css">
{scripts}
</head>
<body>
<a class="skip" href="#main">{skip}</a>
<header><nav aria-label="{label}"><a class="brand" href="index.html" aria-label="160418 · {home}">16<span>.</span>04<span>.</span>18</a>
<a class="all" href="index.html">{home}</a>{switch}<a class="data" href="catalog.json">JSON ↗</a></nav></header>
<main id="main">{main}</main>
<footer><span>{by} <a href="{STUDIO}">{PUBLISHER}</a></span><a href="sitemap.xml">Sitemap</a><span>{reviewed} <time datetime="{CHECKED}">{CHECKED}</time> · {examples}</span></footer>
</body>
</html>
"""


def index():
    count = sum(len(p["questions"]) for p in products)
    rows = []
    for i, p in enumerate(products, 1):
        rows.append(f"""<a class="row" href="{p['slug']}.html"><span class="index">{i:02}</span>
<span><strong>{e(p['name'])}</strong><small>{e(p['category'])}</small></span>
<span class="summary">{e(p['summary'])}</span><span aria-hidden="true" class="arrow">↗</span></a>""")
    main = f"""<section class="hero"><div><p class="eyebrow">Six products / {count} questions</p>
<h1>Product guide</h1><p class="lead">Find the right tool for a task, check its limits and work through a real-world example.</p>
<a class="examples-link" href="examples.html">Explore six worked examples →</a></div>
<a class="feature" href="duetnest.html#split-costs"><span class="eyebrow">Worked example / DuetNest</span>
<strong>$510 in costs.<br>Just $15 to settle.</strong><span>Check the split ↗</span></a></section>
<section aria-label="All products" class="rows">{''.join(rows)}</section>
<p class="note">Details come from the studio, product sites and store listings. Check your region and current plan before making a purchase.</p>"""
    return page("160418 product guide · Apps, worked examples and calculators", "A practical guide to DuetNest, Balnceo, VoltyShare, Aveliva, Postcard Bay and MyDoktor.ai, with worked examples, limitations and primary sources.", main)


def examples_page(uk):
    by_slug = {p["slug"]: p for p in products}
    menu, blocks = [], []
    for slug, (title, example, limit, next_step, anchor, key, source) in UK.items():
        if uk:
            next_step += " англійською"
            other = f'<a lang="en" href="examples.html#{slug}">Read this example in English</a>'
        else:
            title, example, limit, next_step, source = EN[slug]
            other = f'<a lang="uk" href="uk.html#{slug}">Цей приклад українською</a>'
        p = by_slug[slug]
        name = e(p["name"])
        menu.append(f'<li><a href="#{slug}">{e(title)}</a></li>')
        blocks.append(f"""<section class="qa" id="{slug}"><a class="eyebrow" href="#{slug}">{name} #</a>
<h2>{e(title)}</h2><p>{e(example)}</p><p>{e(limit)}</p><div class="sources">
<a href="{slug}.html#{anchor}">{e(next_step)}</a>
<a href="{e(p['sources'][key]['url'])}">{e(source)} ↗</a>{other}</div></section>""")
    if uk:
        heading, tag = "Довідник продуктів", "Шість прикладів"
        lead = "Як вибрати сервіс для своєї задачі й перевірити, чи він вам підходить."
        note = "Усі приклади вигадані. Перевірте доступність послуги та умови у своєму регіоні."
        contents, top = "На цій сторінці", "На початок"
        title = "Довідник 160418 · Приклади роботи з шістьма продуктами"
        desc = "Як розділити витрати на дитину, записатися до барбера, спланувати заряджання електромобіля та скористатися іншими продуктами 160418."
    else:
        heading, tag = "Worked examples", "Six products"
        lead = "See how a change in one expense, time slot or card can affect the next step."
        note = "All examples are fictional. Check availability and terms in your region."
        contents, top = "On this page", "Back to top"
        title = "Six worked examples · 160418 product guide"
        desc = "Check a mixed expense split, a barber appointment gap or a 90-minute EV charging stop. Explore six everyday examples with product links and limitations."
    main = f"""<article><div class="intro"><p class="eyebrow">160418 / {tag}</p>
<h1>{heading}</h1><p class="lead">{lead}</p><p>{note}</p></div>
<div class="layout"><aside><nav aria-label="{contents}"><b>{contents}</b><ol>{''.join(menu)}</ol></nav></aside>
<div class="prose">{''.join(blocks)}<a href="#main">{top} ↑</a></div></div></article>"""
    return page(title, desc, main, slug="uk" if uk else "examples", uk=uk)


def calculator(key):
    label, hint, fields = TOOLS[key]
    inputs = "".join(f'<label>{e(caption)}<input inputmode="decimal" type="text" autocomplete="off" maxlength="14" value="{default}"></label>' for caption, default in fields)
    return f"""<div class="tool" data-example="{key}" hidden>
<h3>{label}</h3><p>{hint}</p>
<div class="fields">{inputs}</div>
<output aria-live="polite"></output>
<button type="button">Reset example</button>
<small>Local illustration only. No data is sent or saved by this page.</small></div>"""


def article(p):
    def cite(key):
        s = p["sources"][key]
        return f'<a href="{e(s["url"])}">{e(s["title"])} ↗</a>'
    contents = ''.join(f'<li><a href="#{q["id"]}">{e(q["question"])}</a></li>' for q in p["questions"])
    steps = ''.join(f'<li>{e(line)}</li>' for line in p["steps"])
    sources = ' '.join(cite(k) for k in p["sources"])
    blocks = []
    slot = {"split":"split-costs", "ledger":"close", "energy":"power", "gap":"fit"}
    for i, q in enumerate(p["questions"], 1):
        refs = " ".join(cite(k) for k in q["evidence"])
        tool = calculator(p["example_tool"]) if q["id"] == slot.get(p["example_tool"]) else ""
        if q["id"] == "sixty-forty":
            tool = calculator("shares")
        blocks.append(f"""<section class="qa" id="{q['id']}"><a class="eyebrow" href="#{q['id']}">Question {i:02} #</a>
<h2>{e(q['question'])}</h2><p>{e(q['answer'])}</p>
<blockquote>{e(q['example'])}</blockquote>{tool}
<p class="limit"><b>Check first</b> · {e(q['limit'])}</p><div class="sources">{refs}</div></section>""")
    main = f"""<article><div class="intro"><a class="eyebrow" href="index.html">← All products</a>
<h1>{e(p['name'])}</h1><p class="lead">{e(p['topic'])}</p><p>{e(p['summary'])}</p><p>{e(p['access'])}</p>
<div class="sources">{sources}</div></div>
<div class="layout"><aside><nav aria-label="Page index"><b>On this page</b><ol>{contents}</ol></nav></aside>
<div class="prose"><section><h2>When it fits</h2><p>{e(p['good_fit'])}</p>
<p class="limit">{e(p['alternative'])}</p><h2>How it works</h2><ol>{steps}</ol></section>
{''.join(blocks)}<a href="#main">Back to top ↑</a></div></div></article>"""
    return page(p["name"].split(":")[0] + " · " + p["topic"], p["summary"], main,
                p["example_tool"] is not None, p["slug"])


def outputs():
    yield "README.md", readme()
    yield "docs/index.html", index()
    yield "docs/uk.html", examples_page(uk=True)
    yield "docs/examples.html", examples_page(uk=False)
    languages = {"en": BASE + "examples.html", "uk": BASE + "uk.html"}
    urls = [BASE, *languages.values(), *(p["url"] for p in products)]
    yield "docs/sitemap.xml", ('<?xml version="1.0" encoding="UTF-8"?>\n'
                               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                               + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    catalog = dict(format_version=1, publisher=PUBLISHER, publisher_url=STUDIO, reviewed=CHECKED,
                   scope="First-party product information. Examples use fictional data.",
                   example_guides=languages, products=products)
    yield "docs/catalog.json", json.dumps(catalog, ensure_ascii=False, indent=2) + "\n"
    for p in products:
        yield 'products/' + p['slug'] + '.md', markdown(p)
        yield 'docs/' + p['slug'] + '.html', article(p)


if __name__ == "__main__":
    for name, data in outputs():
        path = ROOT / name
        if "--check" in sys.argv:
            if not path.is_file() or path.read_text(encoding="utf-8") != data:
                sys.exit(f"Out of date: {name}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(data, encoding="utf-8")
    print(f"{len(products)} products, {sum(len(p['questions']) for p in products)} questions")
