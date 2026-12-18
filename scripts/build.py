"""Build deterministic Markdown, static HTML and a self-contained JSON catalog."""
import json
import sys
from html import escape as e
from pathlib import Path

from content import BASE, CHECKED, PUBLISHER, STUDIO, products
from examples import EN, UK, CASES
from languages import NAMES, TEXT, TOOL_COPY, file_for, public, catalog, localized
from practice import COPY, SPECS, worksheet
from next_steps import LABELS, NEXT, STORE_TASK, destination, store_pair
import pickup

ROOT = Path(__file__).resolve().parents[1]
CARDS = json.loads((ROOT / "scripts/cards.json").read_text(encoding="utf-8"))


def card_path(lang, slug):
    return "cards/" + file_for(lang, slug).removesuffix(".html") + ".png"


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
             *[line for w in p["worksheets"] for line in (
                 f'## [{w["title"]}]({w["url"]})', w["description"], w["instructions"],
                 w["example"], w["limit"], f'[{w["action"]}]({p["sources"][w["source"]]["url"]})')],
             *([f'[{p["composer"]["title"]}]({p["composer"]["url"]})'] if "composer" in p else []),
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
    more = "\n## Interactive tools\n\n"
    for p in products:
        for w in exercises("en",p):
            more += f'- [{w["title"]}]({w["url"]}) · {p["name"]}\n'
        if p["slug"] == "duetnest":
            c = pickup.entry("en")
            more += f'- [{c["title"]}]({c["url"]}) · DuetNest\n'
    more += """
## Work through an example

- [Reconcile expenses across two homes](products/duetnest.md). A $510 month can leave just $15 to reimburse.
- [Check a group’s closing totals](products/balnceo.md). Find a missing five units without collecting anyone’s name.
- [Plan a charging stop](products/voltyshare.md). Distinguish power from energy and a request from a confirmation.
- [Check an appointment gap](products/aveliva.md). Account for preparation and cleanup between visits.
- [Understand TriPeaks](products/postcard-bay.md). Follow the top card through a sequence of moves.
- [Prepare for a doctor visit](products/mydoktor.md). Compare fictional reports and check what the public demo covers.

## Questions by product
"""
    for p in products:
        more += f'\n### [{p["name"]}](products/{p["slug"]}.md)\n\n'
        more += "".join(f'- [{q["question"]}]({q["url"]})\n' for q in p["questions"])
    more += f"""
## Localized guides

Each edition has six product articles, 48 questions, six worked examples, five inline calculators and seven standalone interactive tools. The languages below refer to this guide. Check the linked product for actual app languages and availability.

""" + "\n".join(f'- [{label}]({public(lang, "index")}) · [Examples]({public(lang, "examples")}) · [JSON]({BASE}{catalog(lang)})' for lang,label in NAMES.items()) + f"""

## Reference data

[Download the catalog](docs/catalog.json) for {total} questions with answers, examples, limitations and evidence. Each question has a stable ID within its product. The evidence keys resolve to that product’s sources. The date is the editorial review date. Actual availability and prices can vary.

To read the static website locally, open [docs/index.html](docs/index.html) from a downloaded copy. The tools run entirely in the browser without transmitting inputs. These are original teaching examples. They make no changes to a real account and do not expose the internal implementation of the apps.

[How to maintain and verify the guide](MAINTAINING.md) · [Citation metadata](CITATION.cff)
"""
    return intro + "\n" + "\n".join(rows) + "\n" + more


def page(lang, slug, title, description, main, tool=False):
    t = TEXT[lang]
    home = file_for(lang, "index")
    url = public(lang, slug)
    reviewed = "2026-12-17" if tool == "pickup" else CHECKED
    # Public Google Search Console ownership proof for the guide prefix only.
    verification = ('<meta name="google-site-verification" content="pYHb4ITpGF78ZpRORX76syOWsRnqSLCq0Oy_HapN4W4" />\n'
                    if url == BASE else "")
    alternates = "".join(f'<link rel="alternate" hreflang="{code}" href="{public(code,slug)}">\n' for code in NAMES)
    langs = " ".join(f'<a lang="{code}" hreflang="{code}" href="{file_for(code,slug)}">{name}</a>'
                     if code != lang else f'<strong aria-current="page">{name}</strong>' for code,name in NAMES.items())
    script = '<script src="examples.js" defer></script>' if tool else ''
    preview = ""
    if tool == "pickup":
        script = '<link rel="stylesheet" href="pickup.css">\n<script src="pickup.js" defer></script>'
    if tool == "worksheet":
        script = '<script src="practice.js" defer></script>'
        preview = f"""<meta property="og:image" content="{BASE}{card_path(lang,slug)}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}. {e(description)}">
<meta name="twitter:card" content="summary_large_image">
"""
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; base-uri 'none'; form-action 'none'; connect-src 'none'">
{verification}<link rel="canonical" href="{url}">
{alternates}<link rel="alternate" type="application/json" href="{catalog(lang)}" title="{t['catalog']}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
{preview}<link rel="stylesheet" href="guide.css">
{script}
</head>
<body>
<a class="skip" href="#main">{t['skip']}</a>
<header><nav aria-label="{t['home']}"><a class="brand" href="{home}" aria-label="160418 · {t['home']}">16<span>.</span>04<span>.</span>18</a>
<a class="all" href="{home}">{t['home']}</a><a class="data" href="{catalog(lang)}">JSON ↗</a>
<div class="languages">{langs}</div></nav></header>
<main id="main">{main}</main>
<footer><span>{t['studio']} <a href="{STUDIO}">{PUBLISHER}</a></span><a href="sitemap.xml">{t['sitemap']}</a><span>{t['date']} <time datetime="{reviewed}">{reviewed}</time> · {t['fiction']}</span></footer>
</body>
</html>
"""


def exercises(lang,p):
    keys = [p["slug"]]
    if p["slug"] == "duetnest":
        keys.append("calendar")
    return [worksheet(lang,p,key) for key in keys]


def worksheet_links(lang,p,style=""):
    actions = list(p["worksheets"])
    if "composer" in p:
        actions.append(dict(slug=pickup.SLUG, title=p["composer"]["title"]))
    return " ".join(f'<a class="{style}" href="{file_for(lang,w["slug"])}">{e(w["title"])} →</a>'
                    for w in actions)


def index(lang, items):
    t = TEXT[lang]
    rows = []
    actions = []
    for i, p in enumerate(items, 1):
        actions.append(f'<div><small>{e(p["name"])}</small>{worksheet_links(lang,p)}</div>')
        rows.append(f"""<a class="row" href="{file_for(lang,p['slug'])}"><span class="index">{i:02}</span>
<span><strong>{e(p['name'])}</strong><small>{e(p['category'])}</small></span>
<span class="summary">{e(p['summary'])}</span><span aria-hidden="true" class="arrow">↗</span></a>""")
    main = f"""<section class="hero"><div><p class="eyebrow">{t['count']}</p>
<h1>{t['home']}</h1><p class="lead">{t['lead']}</p>
<a class="examples-link" href="{file_for(lang,'examples')}">{t['explore']} →</a></div>
<a class="feature" href="{file_for(lang,'duetnest')}#split-costs"><span class="eyebrow">{t['example']} / DuetNest</span>
<strong>{t['cost']}<br>{t['settle']}</strong><span>{t['split']} ↗</span></a></section>
<section class="tasks" id="tools"><h2>{COPY[lang]["ui"][5]}</h2><div>{''.join(actions)}</div></section>
<section aria-label="{t['all']}" class="rows"><h2>{t['all']}</h2>{''.join(rows)}</section>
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
{worksheet_links(lang,p)}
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
{worksheet_links(lang,p,"primary")}
<div class="sources">{sources}</div></div>
<div class="layout"><aside><nav aria-label="{t['toc']}"><b>{t['toc']}</b><ol>{contents}</ol></nav></aside>
<div class="prose"><section><h2>{t['fit']}</h2><p>{e(p['good_fit'])}</p>
<p class="limit">{e(p['alternative'])}</p><h2>{t['how']}</h2><ol>{steps}</ol></section>
{''.join(blocks)}<a href="#main">{t['top']} ↑</a></div></div></article>"""
    return page(lang, slug, p["name"].split(":")[0] + " · " + p["topic"], p["summary"], main,
                p["example_tool"] is not None)


def store_choices(key, lang):
    if key not in STORE_TASK:
        return ""
    ios, label, android = store_pair(key, lang)
    return f"""
<div class="store-choices">
<p>{e(STORE_TASK[key][lang])}</p>
<div><a rel="noreferrer" href="{e(ios)}">{e(label)} ↗</a>
<a rel="noreferrer" href="{e(android)}">Google Play ↗</a></div>
</div>"""


def practice_page(lang, p, w):
    key, slug, t = w["key"], p["slug"], TEXT[lang]
    (_, anchor, source, defaults) = SPECS[key]
    (try_it, worked, change, related, local, tools, result, print_label,
     fallback, edit, back) = COPY[lang]["ui"]
    labels = w["labels"]
    controls = []
    if key == "calendar":
        days, week, nights, changes, swap, choose, toggle = labels
        presets = "".join(f'<button type="button" data-pattern="{s}">{s}</button>' for s in ("7-7","2-2-3","2-2-5-5"))
        controls.append(f'<div class="patterns" role="group" aria-label="{choose}">{presets}</div>')
        for i in [1,2]:
            cells = "".join(f'<button type="button" data-night data-day="{toggle} · {week} {i} · {d}"><span>{d}</span><b></b></button>'
                            for d in days.split())
            controls.append(f'<p>{week} {i}</p><div class="week">{cells}</div>')
        controls.append(f'<button type="button" data-swap data-nights="{nights}" data-changes="{changes}">{swap}</button>')
        static = f'<p>{days}</p><p>7-7 · AAAAAAA / BBBBBBB<br>2-2-3 · AABBAAA / BBAABBB<br>2-2-5-5 · AABBBBB / AABBAAA</p>'
    elif key == "mydoktor":
        controls = [f'<label><input type="checkbox" autocomplete="off">{e(label)}</label>' for label in labels]
        static = '<ol>' + ''.join(f'<li>{e(label)}</li>' for label in labels) + '</ol>'
    elif key == "postcard-bay":
        undo, next_set, start, available = labels
        ranks = "".join('<button type="button" data-rank></button>' for _ in range(4))
        controls.append(f"""<p>{start} · <b data-first></b></p>
<div class="ranks" role="group" aria-label="{available}">{ranks}</div>
<button type="button" data-undo>{undo}</button> <button type="button" data-next>{next_set}</button>""")
        static = f'<p>{start} · 7<br>{available} · 8, 4, 6, 5</p>'
    else:
        for label, value in zip(labels, defaults, strict=True):
            mode = 'type="time"' if isinstance(value,str) else (
                'type="text" maxlength="12" inputmode="numeric"' if key == "aveliva"
                else 'type="text" maxlength="12" inputmode="decimal"')
            controls.append(f'<label>{e(label)}<input {mode} autocomplete="off" value="{value}"></label>')
        static = ""
    related_ids = {
        "calendar": ["handover","start-solo"], "duetnest": ["partial-repayment","sixty-forty"],
        "aveliva": ["fit","booking-link"], "voltyshare": ["compare-stops","request"],
        "balnceo": ["close","cash-out-twice"], "postcard-bay": ["rules","move"],
        "mydoktor": ["timeline","ai-role"]
    }
    questions = {q["id"]: q["question"] for q in p["questions"]}
    links = "".join(f'<li><a href="{file_for(lang,slug)}#{k}">{e(questions[k])}</a></li>'
                    for k in [anchor, *related_ids[key]])
    links += "".join(f'<li><a href="{file_for(lang,other["slug"])}">{e(other["title"])}</a></li>'
                     for other in p["worksheets"] if other != w)
    if key == "calendar":
        links += f'<li><a href="{file_for(lang,pickup.SLUG)}">{e(p["composer"]["title"])}</a></li>'
    action = p["sources"][source]
    title, copy_label, success, manual, privacy, source_note = LABELS[lang].split("|")
    target = destination(action["url"])
    note = f'<small>{e(source_note)}</small>' if target != action["url"] else ""
    if key == "calendar":
        # Both stores are available by the result. Offer the next exercise here.
        cta = f'<a class="primary" href="{file_for(lang, pickup.SLUG)}">{e(p["composer"]["title"])} →</a>'
    else:
        cta = f'<a class="primary" href="{e(target)}">{e(w["action"])} ↗</a>{note}'
    public_link = e(w["url"])
    main = f"""<article class="practice"><div class="intro">
<a class="eyebrow" href="{file_for(lang,'index')}#tools">← {tools}</a> / <a href="{file_for(lang,slug)}">{e(p['name'])}</a>
<h1>{e(w["title"])}</h1><p class="lead">{e(w["description"])}</p></div>
<div class="worksheet"><section class="work">
<h2>{try_it}</h2><p>{e(w["instructions"])}</p>
<noscript>{static}<p>{fallback}</p></noscript>
<div data-practice="{key}" hidden>
<div class="controls {key}" role="group" aria-label="{edit if defaults else try_it}">{''.join(controls)}</div>
<output aria-label="{result}" aria-live="polite" aria-atomic="true"></output>
<div class="buttons"><button type="button" data-reset>{t["reset"]}</button>
<button type="button" data-print>{print_label}</button></div>
<small>{local}</small></div>{store_choices(key, lang)}
<div class="share-example">
<button type="button" data-copy data-success="{e(success)}" data-manual="{e(manual)}" hidden>{e(copy_label)}</button>
<small hidden>{e(privacy)}</small>
<span role="status" aria-live="polite"></span>
<a href="{public_link}" hidden>{public_link}</a>
</div>
<a class="card-link" href="{card_path(lang,w["slug"])}" download>{e(CARDS[lang][0])}</a>
</section>
<section class="method" id="example"><h2>{worked}</h2><p>{e(w["example"])}</p>
<h2>{change}</h2><p>{e(w["limit"])}</p>
<div class="next-step"><h2>{e(title)}</h2><p>{e(NEXT[key][lang])}</p>
{cta}
<small><a href="{e(action['url'])}">{e(action["title"])}</a> · {t["date"]} {action["checked"]}</small></div></section></div>
<section class="related" id="questions"><h2>{related}</h2><ul>{links}</ul>
<a href="{file_for(lang,slug)}">{back} · {e(p["name"])} →</a></section></article>"""
    return page(lang, w["slug"], w["title"] + " · " + p["name"].split(":")[0],
                w["description"], main, tool="worksheet")


def outputs():
    yield "README.md", readme()
    languages = {code: public(code, "examples") for code in NAMES}
    catalogs = {code: BASE + catalog(code) for code in NAMES}
    urls = []
    for lang,t in TEXT.items():
        entries = localized(lang)
        for p in entries:
            p["worksheets"] = exercises(lang,p)
            if p["slug"] == "duetnest":
                c = p["composer"] = pickup.entry(lang)
                urls.append(c["url"])
                main = pickup.content(lang, p["worksheets"][1])
                yield "docs/" + file_for(lang,pickup.SLUG), page(
                    lang, pickup.SLUG, c["title"] + " · DuetNest", c["description"], main, tool="pickup")
            for w in p["worksheets"]:
                urls.append(w["url"])
                yield "docs/" + file_for(lang,w["slug"]), practice_page(lang,p,w)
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
