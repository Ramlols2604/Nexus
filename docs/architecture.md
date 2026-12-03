# Architecture

Nexus maps insider trading networks from SEC Form 4 filings. It stores them in a Neo4j graph and flags unusual patterns. It never accuses anyone. Flags use neutral wording and link to the raw filing. Users are compliance officers and financial journalists.

## Data flow

```
EDGAR -> fetcher -> disk cache -> parser -> loader -> Neo4j
Neo4j -> algorithms and detectors -> Flask JSON API -> Vite and Cytoscape UI
```

1. The fetcher only fetches and caches.
2. The parser is pure. XML in, dataclasses out.
3. The loader is the only code that writes to Neo4j.
4. Detectors return flags with evidence.
5. The API is read only.

## Data sources

- Submissions API (`data.sec.gov/submissions/CIK##########.json`) to list filings.
- Form 4 XML on `sec.gov/Archives` for the trade data.
- Insider Transactions Data Sets (quarterly bulk files) for backfill.
- EDGAR full-text search only for enrichment, such as 8-K text near trades. It is a poor way to pull Form 4 trades.

## EDGAR etiquette

- Send a User-Agent with the user's name and email from `.env`.
- Stay under 5 requests per second.
- Cache every raw response to disk. Never fetch twice.

## Graph model

Nodes:

- Person(cik, name)
- Company(cik, name, ticker)
- Filing(accession, filed_at, form)
- Trade(id, date, code, shares, price, direction, is_10b5_1)

Edges:

- INSIDER_OF(title, is_director, is_officer, is_ten_pct)
- MADE
- IN
- REPORTED_IN

Derived edges, added later: SHARES_BOARD_WITH, CO_TRADES_WITH.

There are unique constraints on all ids. Only open-market buys (P) and sells (S) feed detection.

## Algorithms

These are written by hand first, then checked against Cypher:

- Depth-limited BFS
- Shortest path
- DFS
- Connected components

## Flags

Detectors return flags with evidence. Wording is neutral and describes a pattern, never intent. Every flag links to the raw filing.

## Folder structure

```
src/nexus/
  edgar/      fetcher and cache
  parse/      Form 4 XML to dataclasses
  graph/      schema and loader
  algo/       traversal algorithms
  detect/     detectors
  api/        Flask JSON API
  config.py
  cli.py
tests/
data/raw/     gitignored
data/fixtures/
docs/
web/          Vite, vanilla JS, Cytoscape.js, D3 for the timeline
.github/workflows/
docker-compose.yml
pyproject.toml
.env.example
```

## Frontend

Vite and vanilla JS. Cytoscape.js draws the network. D3 is used for the timeline only.

Design follows a Financial Times feel: serif type, warm off-white paper, muted tones, thin rules, data first. Banned: gradients, lucide icons, purple, black backgrounds, bento grids, fake testimonials, neon colors.

## Milestones

- M1 Ingest
- M2 Graph
- M3 Detect
- M4 UI
