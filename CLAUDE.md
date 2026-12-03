# Nexus

Nexus maps insider trading networks from SEC Form 4 filings. It stores them in a Neo4j graph and flags unusual patterns. It never accuses anyone. Flags use neutral wording and link to the raw filing. Users are compliance officers and financial journalists.

See docs/architecture.md for the full design.

## Rules

- Work in small steps. Stop after each step and wait for the user.
- Python 3.12. Keep code simple. Basic libraries only: requests, lxml, neo4j driver, flask, pytest, ruff. No clever abstractions.
- No FastAPI, no SSE, no LLM agents, no Ollama, no async.
- Frontend later: Vite, vanilla JS, Cytoscape.js for the network, D3 for the timeline only.
- Design: Financial Times feel. Serif type, warm off-white paper, muted tones, thin rules, data first. Banned: gradients, lucide icons, purple, black backgrounds, bento grids, fake testimonials, neon colors.
- Git: main is protected. One branch per issue, named feat/N-short-name. Conventional Commits. Small commits. Squash merge. PRs say "Closes #N". Use the gh CLI. Never push to main.
- Make surgical edits. Do not rewrite files you did not need to change.
- No em dashes and no semicolons in prose, docs, and commit messages.
- EDGAR: send a User-Agent with the user's name and email from .env. Stay under 5 requests per second. Cache every raw response to disk. Never fetch twice.
