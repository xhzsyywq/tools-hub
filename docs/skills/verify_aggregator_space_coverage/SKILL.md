# Verify Aggregator Space Coverage and Search

## Research how others built the same thing first

- Search for existing aggregators, open source collectors and price or deal indexes for the same category before building. Note their data routes, such as direct platform scraping, shared quote tables, community submissions or search APIs, not only their page layout.

- Record the comparable coverage numbers you find, such as item count, shop or source count and refresh cadence. Treat the strongest comparable the user has seen as the benchmark, and say plainly when a route cannot reach it and why, such as a captcha wall on one platform.

- Prefer reusing an existing collector, dataset or quote table over writing a new scraper for each source. Coverage usually comes from the data route, not from the interface.

## Build for coverage and freshness

- Count what actually landed after the first import, split by source, and compare it with the benchmark before calling the Space ready. A small first batch is a starting point to expand, not a finished aggregator.

- Deduplicate across sources and keep the fields a user decides on, such as price, stock, quota, card requirement, threshold and expiry. Mark near expiry and already claimed state where the category has them.

- State the refresh cadence and the last refresh time in the Space and in the delivery message, so stale data is visible instead of silent.

## Make it browsable like a shop, not only patrolled

- Open on a populated listing the user can browse and search by hand. A scheduled patrol or refresh that fills a back room while the visible page holds no items and no working search is not a delivered aggregator.

- Treat subscriptions, watchlists and favourites as priority weighting inside the full listing, not as the only items shown. Subscribed categories rank higher and get flagged, and everything else stays browsable and searchable.

- Wire every visible control to a real result before delivery. A patrol or refresh button runs the same search the page shows, returns items onto that page, and reports how many it found. A button that does nothing visible is a defect, not a placeholder.

- Read the scoring method from the reference the user supplied, such as discount, condition, seller credit and included accessories for used listings, and show the inputs behind each score. Do not invent a score the reference does not support.

- Test the manual path end to end before delivery. Open one result from the listing, then run the patrol or refresh control and confirm the page itself updates with items.

## Test search the way the user will type

- Test search before delivery with partial words, multi word queries and the user's own language terms for the category, not only exact full titles. Whole string matching that finds nothing for a normal query is a broken search, however many rows sit behind it.

- Search across the fields a user would name, such as title, category, quota, threshold, shop and requirement tags, and show the hit count for the query.

- Verify one known item is findable by a fragment of its name and one category term returns a sensible set. Fix tokenisation and field coverage before delivery when either test fails.

## Present the result with its limits

- Report coverage as verified counts, items, shops or sources, and the benchmark they were compared against, plus what route is still blocked and what would close the gap.

- Name the refresh schedule you actually set and read it back before delivery. Do not keep refreshing a Space the user said they will run themselves.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Import a comparable open dataset first and add live sources after, so coverage is useful from the first version while scrapers are still being wired.

- Ask the user for the reference aggregator they judge against when they mention one, and benchmark against that exact count instead of a generic similar site.
