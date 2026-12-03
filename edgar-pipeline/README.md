# EDGAR pipeline

> The batch pipeline inside fredgar-ai: SEC fair-access settings today, then a Dagster, dbt-on-DuckDB and MLflow stack that ingests and models EDGAR filings for fredgar-ai and bamr87/law-ai.

This directory was the standalone repository [bamr87/edgar-pipeline](https://github.com/bamr87/edgar-pipeline) until 2026-12-03, when it moved here with its full history ([ADR 0002](../docs/adr/0002-absorb-edgar-pipeline.md)): `git log -- edgar-pipeline/` shows every commit, and issue references in those messages read `bamr87/edgar-pipeline#N`. It is its own Python package (`edgar-pipeline`, src layout) beside the Django app in [`../src/`](../src/); nothing there imports it yet.

**What works today:** the SEC fair-access config helpers (EDGP-001). EDGP-002 to EDGP-006 are planned. The requirements are FR-PIP-001 to FR-PIP-006 in [PRD.md §4.7](../PRD.md#47-edgar-pipeline-absorbed-from-bamr87edgar-pipeline), and the features keep their EDGP ids in [features/features.yml](../features/features.yml).

## Quick start

Requires Python 3.11 or later. From this directory:

```bash
pip install -e '.[dev]' && pytest
```

`pytest` here uses this directory's own configuration in [`pyproject.toml`](pyproject.toml), not the Django settings at the repo root, so it also runs from fredgar-ai's dev virtualenv without installing the package (`make pipeline` from the root). Ruff extends the root's rules: `ruff check edgar-pipeline` from the root, as CI's `lint` job runs it; the `edgar-pipeline` job in [`ci.yml`](../.github/workflows/ci.yml) runs the tests.

The `orchestration` extra adds Dagster, dbt-duckdb, DuckDB and MLflow for the planned phase 2 and 3 work. No code uses them yet, so install it only to start that work:

```bash
pip install -e '.[dev,orchestration]'
```

In zsh, keep the quotes around the extras, or the shell reads the brackets as a glob and stops with "no matches found".

## Configuration

Settings come from environment variables, and [.env.example](.env.example) lists every one with a comment. Nothing loads a `.env` file automatically, so export them in your shell.

`EDGAR_USER_AGENT` is required before any SEC request. SEC fair access ([Accessing EDGAR Data](https://www.sec.gov/os/accessing-edgar-data)) asks every client to send a descriptive User-Agent with a real contact: an email address or a URL. `edgar_pipeline.config.user_agent()` raises `ConfigError`, a `ValueError`, when the variable is unset, blank or has no contact, rather than sending a placeholder:

```bash
export EDGAR_USER_AGENT='Acme Research jane@example.com'
```

The Django app reads its contact from `USER_AGENT_EMAIL` instead ([`../src/.env.example`](../src/.env.example)). The two settings stay separate until the pipeline makes its first SEC request (EDGP-002); ADR 0002 records why.

## Layout

| Path | What lives there |
| --- | --- |
| `src/edgar_pipeline/config.py` | SEC fair-access settings: the User-Agent, the 10 requests per second cap, CIK validation, the submissions URL |
| `tests/` | The pytest suite |
| `pyproject.toml` | The package, its extras (`dev`, `orchestration`), and its pytest and Ruff settings |
| `.env.example` | Every environment variable the package reads |
