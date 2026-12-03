# Nexus

Nexus maps insider trading networks from SEC Form 4 filings. It stores them in a Neo4j graph and flags unusual patterns. It never accuses anyone. Flags use neutral wording and link to the raw filing. It is built for compliance officers and financial journalists.

## Stack

- Python 3.12 with requests, lxml, the Neo4j driver and Flask
- Neo4j 5 Community
- Vite, vanilla JS and Cytoscape.js for the UI, to come later
- pytest and ruff

See docs/architecture.md for the design.

## Local setup

1. Clone the repo and create a virtual environment with `python3.12 -m venv .venv`, then activate it.
2. Install with `pip install -e ".[dev]"`.
3. Copy `.env.example` to `.env` and fill in your EDGAR User-Agent (name and email) and the Neo4j values.
4. Start Neo4j with `docker compose up -d`.
5. Check the setup with `ruff check` and `pytest`.
