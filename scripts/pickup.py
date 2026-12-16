"""A local message composer. Only the fixed example and translations are published."""
from html import escape
import json
from pathlib import Path
from languages import file_for, public

SLUG = "pickup-time-message"
COPY = json.loads(Path(__file__).with_suffix(".json").read_text(encoding="utf-8"))
EXAMPLE = {
    "en": ("January 9", "5:00 PM", "6:00 PM"),
    "uk": ("9 січня", "17:00", "18:00"),
    "pl": ("9 stycznia", "17:00", "18:00"),
    "de": ("9. Januar", "17:00", "18:00"),
    "es": ("9 de enero", "17:00", "18:00"),
}
APPLE = "https://apps.apple.com/app/id6783102190?ppid=f3d99180-41ef-4062-9573-8cb3dd4e76d3"
PLAY = "https://play.google.com/store/apps/details?id=app.duetnest.mobile"


def entry(lang):
    c = COPY[lang]
    return dict(title=c["title"], description=c["description"], url=public(lang, SLUG))


def content(lang, calendar):
    c = {key: escape(value) for key, value in COPY[lang].items()}
    date, before, after = EXAMPLE[lang]
    example = c['first'].format(d=date, a=before, b=after) + " " + c['ending']
    return f"""<article class="pickup">
<a class="eyebrow" href="{file_for(lang,'duetnest')}#handover">← DuetNest</a>
<h1>{c['question']}</h1>
<p class="lead">{c['intro']}</p>
<div id="composer" hidden>
<section class="pickup-fields">
<label>{c['day']}<input id="day" type="date" required autocomplete="off"></label>
<div class="hours">
<label>{c['agreed']}<input id="before" type="time" required autocomplete="off" value="17:00"></label>
<label>{c['proposed']}<input id="after" type="time" required autocomplete="off" value="18:00"></label>
</div>
<p id="who">{c['who']}</p>
<div class="choice" role="group" aria-labelledby="who">
<button type="button" id="me" aria-pressed="true">{c['me']}</button>
<button type="button" id="them" aria-pressed="false">{c['them']}</button>
</div>
<p id="warn" role="alert" hidden>{c['invalid']}</p>
</section>
<section class="preview">
<h2>{c['preview']}</h2>
<p id="message" aria-live="polite" data-first="{c['first']}" data-second="{c['second']}" data-ending="{c['ending']}"></p>
<div class="actions"><button id="copy" type="button">{c['copy']}</button><button id="reset" type="button">{c['reset']}</button></div>
<p id="state" role="status" data-copied="{c['copied']}" data-select="{c['select']}">{c['reminder']}</p>
</section>
</div>
<noscript><h2>{c['example']}</h2><p>{example}</p></noscript>
<p class="local">{c['privacy']}</p>
<section class="follow">
<div><h2>{c['agreedTitle']}</h2><p>{c['step']}</p></div>
<div class="destinations"><a href="{APPLE}" target="_blank" rel="noopener noreferrer">App Store ↗</a>
<a href="{PLAY}" target="_blank" rel="noopener noreferrer">Google Play ↗</a></div>
</section>
<a href="{file_for(lang,calendar['slug'])}">{escape(calendar['title'])} →</a>
</article>"""
