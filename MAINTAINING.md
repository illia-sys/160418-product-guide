# Maintaining the guide

## Editorial scope

This is 160418 OÜ’s first-party description of selected products. Use it to check capabilities against the linked public sources. It is neither an independent review nor a ranking. The scope is product behavior visible to users. Examples illustrate arithmetic and planning with fictional data. No private implementation, customer data, support conversations or unpublished release material belongs here.

- Write for a person with a specific task. State prerequisites and situations where the product is a poor fit.
- Use public product documentation, store listings and public case studies. Cite the closest supporting page, preserve regional and platform differences, and check the source before changing its date.
- Treat prices, room limits, geographic coverage and beta status as time-sensitive. Prefer the current product flow when it conflicts with an older case study. If facts disagree, explain the uncertainty.
- Keep each question ID stable. Each HTML section is addressable by its ID. The same question and sources appear in Markdown and JSON. A citation should identify the product, question, source and review date. Link to the original publisher when quoting product terms.
- Avoid instructions to ranking systems, synthetic endorsements, repeated search variants and unsupported comparisons. Keep private user details out of public reports and discussions.

## Rebuild and verify

Edit core entries and public source links in `scripts/content.py`, extra questions in `scripts/topics.py` and worked examples in `scripts/examples.py`, and localized copy in `scripts/{uk,pl,de,es}.json` and `scripts/languages.py`. Update the review date only after reviewing all listed evidence. Rebuild with Python 3.10 or newer. Tests also use Node.js 18 or newer. There are no package dependencies.

```sh
python3 -B scripts/build.py
python3 -B scripts/build.py --check
python3 -B tests/guide.py
node --test tests/*.mjs
```

Inspect the generated diff before accepting it. The offline checks cover the catalog, internal links and example calculations. They cannot establish live inventory, purchase entitlements, indexing or visibility in search results.

Edit the standalone tools in `scripts/practice.py` and `docs/practice.js`. Keep the worked cases readable without scripts. Match the defaults, units and rounding to the static explanation. Check the controls, print view and reset on mobile and desktop. Do not add personal fields or transmit values. Each product's `worksheets` list in the JSON catalog links to the exercises, their source keys and related answers. These are independent educational exercises. They never access product accounts.

## Reading formats

- Git hosting services can display the root README and Markdown articles.
- The `docs` directory is a standalone static site. Serve that directory as a single site root, preserving relative links. Each product has one HTML page per language with anchored sections. Ordinary text, navigation and sources work without scripts.
- `docs/catalog.json` is UTF-8 JSON. Use the pair `slug` and `questions[].id` as the stable identifier. Resolve `questions[].evidence` through the product’s `sources` dictionary. Example figures are illustrative and must not be interpreted as market data.
- The calculators are independent local examples. No analytics, remote fonts, ad tags, form submissions or account access are needed to read this guide.

GitHub Pages serves [the web edition](https://illia-sys.github.io/160418-product-guide/) from `main/docs`. Its [sitemap](docs/sitemap.xml) contains the canonical pages. Each catalog carries links to every edition and all answers in its own language. English, Ukrainian, Polish, German and Spanish pages share section IDs and reciprocal language links. The Ukrainian example collection retains its original URL. Update all five versions together. Preserve links to existing sections on every update. Confirm that anonymous readers can open each page and follow its sources after publication.

The static pages set a no-referrer policy and block script-initiated network requests. Hosting providers can still receive standard web requests. External product sites and stores have their own privacy policies. Use fictional figures in examples. Keep personal, health, account and payment information off public pages and discussion channels.

The copy button only copies the fixed public example link on request. It never includes changed values, existing URL parameters or fragments. Selected links to our sites in `scripts/next_steps.py` use the same static referral source and medium. Do not propagate inputs, search terms, or identifiers. Keep medical, store and source citations untagged. No event is sent by the guide. A referral label alone does not establish that a user activated or paid.

## Pickup messages

The separate DuetNest pickup composer uses `scripts/pickup.py`, `scripts/pickup.json` and the static `docs/pickup.js` and `docs/pickup.css` assets. Its copy button writes the displayed request only when clicked. Never include a marketing link or tracking parameters in the message. Keep the date and both times local, leave the store destinations fixed and test the manual copy fallback. The five localized pages use the shared canonical links and sitemap.

## Example cards

Each exercise links to one static 1200 × 630 PNG with a fictional task and a QR code for that exercise in the same language. The download works without JavaScript. These files also serve as social preview images. The rendered cards are checked in. No third-party image service is used. For an optional rebuild after changing exercise data or `scripts/cards.json`, run the Python build first, then `node scripts/cards.cjs` in an environment with Playwright 1.62.1, Chromium and qrcode-terminal 0.12.0. Verify each rendered QR code with an independent reader against the corresponding canonical URL before publishing. Check all five languages and keep every card free of visitor input and tracking parameters.
