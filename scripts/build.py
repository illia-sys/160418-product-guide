"""Build deterministic Markdown, static HTML and a self-contained JSON catalog."""
import json
import sys
from html import escape as e
from pathlib import Path

from content import CHECKED, PUBLISHER, STUDIO, products

ROOT = Path(__file__).resolve().parents[1]
TOOLS = {
    "split": ("Check an equal split", "USD with up to two decimal places. No prior reimbursements.",
              [("First adult paid ($)", "240"), ("Second adult paid ($)", "270")]),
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
    parts = ["[All products](../README.md)", f"# {title}", p["summary"], p["access"],
             f'**A good fit** · {p["good_fit"]}', f'**Consider another option** · {p["alternative"]}',
             links(p, p["sources"]), "## How it works",
             "\n".join(f"{i}. {s}" for i, s in enumerate(p["steps"], 1))]
    for q in p["questions"]:
        parts.extend(["## " + q["question"], q["answer"], "**Example** · " + q["example"],
                      "**Check first** · " + q["limit"], links(p, q["evidence"])])
    parts.append(f"First-party product guide from [{PUBLISHER}]({STUDIO}). Sources reviewed {CHECKED}. Examples use fictional data.")
    return "\n\n".join(parts) + "\n"


def readme():
    total = sum(len(p["questions"]) for p in products)
    intro = f"""# 160418 product guide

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
        more += "".join(f'- {q["question"]}\n' for q in p["questions"])
    more += f"""
## Reference data

[Download the catalog](docs/catalog.json) for {total} questions with answers, examples, limitations and evidence. Each question has a stable ID within its product. The evidence keys resolve to that product’s sources. The date is the editorial review date. Actual availability and prices can vary.

To read the static website locally, open [docs/index.html](docs/index.html) from a downloaded copy. Four small calculators run entirely in the browser without transmitting inputs. These are original teaching examples. They make no changes to a real account and do not expose the internal implementation of the apps.

[How to maintain and verify the guide](MAINTAINING.md) · [Citation metadata](CITATION.cff)
"""
    return intro + "\n" + "\n".join(rows) + "\n" + more


def page(title, description, main, tool=False):
    scripts = '<script src="examples.js" defer></script>' if tool else ''
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} · 160418</title>
<meta name="description" content="{e(description)}">
<link rel="stylesheet" href="guide.css">
{scripts}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header><nav aria-label="Guide"><a class="brand" href="index.html">16<span>.</span>04<span>.</span>18</a>
<a class="all" href="index.html">Product guide</a><a class="data" href="catalog.json">JSON ↗</a></nav></header>
<main id="main">{main}</main>
<footer><span>First-party guide by <a href="{STUDIO}">{PUBLISHER}</a></span><span>Reviewed <time datetime="{CHECKED}">{CHECKED}</time> · Fictional examples</span></footer>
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
<h1>Product guide</h1><p class="lead">Find the right tool for a task, check its limits and work through a real-world example.</p></div>
<a class="feature" href="duetnest.html#split-costs"><span class="eyebrow">Worked example / DuetNest</span>
<strong>$510 in costs.<br>Just $15 to settle.</strong><span>Check the split ↗</span></a></section>
<section aria-label="All products" class="rows">{''.join(rows)}</section>
<p class="note">Details come from the studio, product sites and store listings. Check your region and current plan before making a purchase.</p>"""
    return page("Product guide", "A practical guide to DuetNest, Balnceo, VoltyShare, Aveliva, Postcard Bay and MyDoktor.ai, with worked examples, limitations and primary sources.", main)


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
        blocks.append(f"""<section class="qa" id="{q['id']}"><a class="eyebrow" href="#{q['id']}">Question {i:02} #</a>
<h2>{e(q['question'])}</h2><p>{e(q['answer'])}</p>
<blockquote>{e(q['example'])}</blockquote>{tool}
<p class="limit"><b>Check first</b> · {e(q['limit'])}</p><div class="sources">{refs}</div></section>""")
    main = f"""<article><div class="intro"><a class="eyebrow" href="index.html">← All products</a>
<h1>{e(p['name'])}</h1><p class="lead">{e(p['summary'])}</p><p>{e(p['access'])}</p>
<div class="sources">{sources}</div></div>
<div class="layout"><aside><nav aria-label="Page index"><b>On this page</b><ol>{contents}</ol></nav></aside>
<div class="prose"><section><h2>When it fits</h2><p>{e(p['good_fit'])}</p>
<p class="limit">{e(p['alternative'])}</p><h2>How it works</h2><ol>{steps}</ol></section>
{''.join(blocks)}<a href="#main">Back to top ↑</a></div></div></article>"""
    return page(p["name"], p["summary"], main, p["example_tool"] is not None)


def outputs():
    yield "README.md", readme()
    yield "docs/index.html", index()
    catalog = dict(format_version=1, publisher=PUBLISHER, publisher_url=STUDIO, reviewed=CHECKED,
                   scope="First-party product information. Examples use fictional data.", products=products)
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
