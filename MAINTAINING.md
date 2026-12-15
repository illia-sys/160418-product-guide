# Maintaining the guide

## Editorial scope

This is 160418 OÜ’s first-party description of selected products. Use it to check capabilities against the linked public sources. It is neither an independent review nor a ranking. The scope is product behavior visible to users. Examples illustrate arithmetic and planning with fictional data. No private implementation, customer data, support conversations or unpublished release material belongs here.

- Write for a person with a specific task. State prerequisites and situations where the product is a poor fit.
- Use public product documentation, store listings and public case studies. Cite the closest supporting page, preserve regional and platform differences, and check the source before changing its date.
- Treat prices, room limits, geographic coverage and beta status as time-sensitive. Prefer the current product flow when it conflicts with an older case study. If facts disagree, explain the uncertainty.
- Keep each question ID stable. Each HTML section is addressable by its ID. The same question and sources appear in Markdown and JSON. A citation should identify the product, question, source and review date. Link to the original publisher when quoting product terms.
- Avoid instructions to ranking systems, synthetic endorsements, repeated search variants and unsupported comparisons. Keep private user details out of public reports and discussions.

## Rebuild and verify

Edit the entries in `scripts/content.py`. Update the review date only after reviewing all listed evidence. Rebuild with Python 3.10 or newer. Tests also use Node.js 18 or newer. There are no package dependencies.

```sh
python3 -B scripts/build.py
python3 -B scripts/build.py --check
python3 -B tests/guide.py
node --test tests/calculations.mjs
```

Inspect the generated diff before accepting it. The offline checks cover the catalog, internal links and example calculations. They cannot establish live inventory, purchase entitlements, indexing or visibility in search results.

## Reading formats

- Git hosting services can display the root README and Markdown articles.
- The `docs` directory is a standalone static site. Serve that directory as a single site root, preserving relative links. Each product has one HTML page with anchored sections. Ordinary text, navigation and sources work without scripts.
- `docs/catalog.json` is UTF-8 JSON. Use the pair `slug` and `questions[].id` as the stable identifier. Resolve `questions[].evidence` through the product’s `sources` dictionary. Example figures are illustrative and must not be interpreted as market data.
- The calculators are independent local examples. No analytics, remote fonts, ad tags, form submissions or account access are needed to read this guide.

For a public web edition, use one primary URL per article and link it from the relevant official product pages. Set sitemap URLs only after a permanent host and path exist. Confirm that anonymous readers can open each page, read the main text and follow its sources.
