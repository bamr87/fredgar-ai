# Product Requirements Document (PRD): Fredgar AI

> Product vision, scope and roadmap for Fredgar AI, with what is implemented today marked apart from what is planned.

**How to use this document:** product vision, roadmap, and “implemented vs planned” live here. For **architecture**, **every REST route**, and **management commands**, use the technical index at [`docs/README.md`](docs/README.md) — especially [`docs/architecture.md`](docs/architecture.md) and [`docs/api-and-cli.md`](docs/api-and-cli.md). Anything labeled *future*, *roadmap*, or *aspirational* may not exist in the codebase yet. Open work is tracked in [GitHub Issues](https://github.com/bamr87/fredgar-ai/issues), the backlog of record.

## 1. Document overview

### 1.1 Missions

Fredgar AI's direction is to become the ultimate open home for all things financial — data, tools, resources and transparency, gathered in one place that anyone can inspect and reuse.

1. **Provide data, tools, resources and transparency for all stakeholders, finance professionals and the general public.** Analysts, researchers, operators, builders, and retail and prosumer investors are first-class audiences. The aim is a shared, open commons: the same sources, the same tools, and the same trail of evidence for everyone.
2. **Make every public financial fact queryable, reproducible and auditable, and let AI explain it only with citations.** The path starts with SEC EDGAR company data and FRED macro series and widens from there. The structured warehouse is the system of record; every figure and enrichment claim keeps a path to its evidence; estimates are never blended with reported facts; optional AI stays grounded in retrieved source text rather than replacing it.
3. **Put that record in every builder's and operator's hands, and make joining private company lists to public issuers effortless and auditable.** Serve it through a versioned API, a clear interface and a public mirror, so developers can integrate anywhere and operators can match CRM lists to SEC issuers with a trail of evidence — an open toolkit for working with all things financial.

These missions set the course; they do not claim the work is finished. They serve the goals in §2.1 and the differentiation in §2.3. They are also [constitution](docs/constitution.md) §1; changing them requires an amendment (constitution §8).

### 1.2 Purpose

This PRD describes **Fredgar AI** (FRED + EDGAR, with AI; repository: **fredgar-ai**): a web-oriented system to extract, normalize, and explore **SEC EDGAR** company and filing data alongside **FRED** macro series, with a path toward **AI-assisted** interpretation and summaries. The long-term vision includes LLM-driven parsing, narrative insights, and rich visualizations; the **current product** emphasizes **direct SEC APIs**, a **structured warehouse** (companies, filings, XBRL facts, derived metrics), a **versioned REST API**, and a **React** UI.

### 1.3 Scope

| Area | Status |
|------|--------|
| **In scope (vision)** | EDGAR discovery and sync; structured financial and filing data; API and UI for search and exploration; optional macro series (FRED); future AI summaries, charts, accounts, and alerts. A Django-free valuation toolkit for decision analysis (`jevv/`): time value of money, value vectors and velocity, advisory only. |
| **In scope (shipped today)** | Django + DRF backend; `sec_edgar` (SEC client, HTM ingest, submissions/facts sync); `warehouse` models and CRM staging/match flows; `public_data` + FRED; Vite/React frontend; Docker Compose; CI (Ruff, migrations, pytest, frontend build). |
| **Out of scope (near term)** | Real-time trading, brokerage integration, custom model training, non-SEC primary sources (except optional FRED and future third-party enrichments). |

### 1.4 Version history

| Version | Date | Notes |
|---------|------|--------|
| 1.0 | 2025-08-19 | Initial draft (AI-centric analyzer concept). |
| 1.1 | 2025-08-19 | User stories added. |
| 2.0 | 2026-03-28 | Aligned with implemented stack; removed duplicate sections; added implementation status and roadmap split. |
| 2.1 | 2026-09-20 | Distributed extract storage spec (incremental EDGAR/FRED cache, Kaggle + local clean snapshots). |
| 2.2 | 2026-09-20 | Bonus: Kaggle inbound identify/extract/enrich for companies, industries, markets, economies. |
| 2.3 | 2026-11-16 | Three missions added as §1.1, aiming to be the ultimate open home for all things financial (constitution amendment 0002); later §1 headings renumbered. |
| 2.4 | 2026-12-03 | §4.7 EDGAR pipeline: bamr87/edgar-pipeline absorbed with its history; its FR1–FR6 become FR-PIP-001 to FR-PIP-006, its features keep their EDGP ids (ADR 0002). |
| 2.5 | 2026-12-03 | §1.3 scope sentence and §4.8: the Django-free valuation toolkit `jevv/` (constitution amendment 0004); FR-VAL-001 to FR-VAL-005 and NFR-VAL-001 to NFR-VAL-003 proposed. |

### 1.5 Stakeholders

- **Product owner / development**: Core maintainers of this repository.
- **Engineering**: Backend (Django), frontend (React/TypeScript), data/SEC integration.
- **End users**: All stakeholders, finance professionals and the general public, including analysts, researchers, operators matching CRM data to SEC issuers, developers using the API, and retail and prosumer investors.
- **External**: SEC fair-access and `User-Agent` policy; FRED API terms when used.

---

## 2. Business goals and objectives

### 2.1 Goals

- Make EDGAR company metadata, filings, and XBRL facts **queryable and reproducible** via API and UI.
- Reduce manual work to **find, sync, and join** SEC data with internal company lists (CRM).
- Over time, add **AI-assisted** explanations and charts without sacrificing traceability to source filings.

### 2.2 Success metrics (aspirational)

Targets below apply once a hosted product and user base exist; the open-source repo is primarily **engineering-quality** driven.

- Adoption and engagement (session time, return rate) for a future hosted tier.
- **Data quality**: sync idempotency, fact coverage vs. SEC companyfacts for sampled issuers.
- **Optional AI**: when enabled, summary accuracy spot-checked against filing text.
- Qualitative feedback (NPS-style) for hosted offerings.

### 2.3 Market context

The market for financial data and filing analysis is crowded (aggregators, terminals, EDGAR mirrors). Differentiation for this product is **transparent SEC-sourced pipelines**, **API-first design**, **CRM-to-CIK workflows**, and planned **LLM layer** on top of structured facts—not a black-box terminal.

---

## 3. Target audience and personas

### 3.1 Audience

- **Analysts / operators**: Sync issuers, filings, facts; match internal company titles to SEC entities.
- **Researchers / students**: Explore metadata, filings, and facts via API or UI.
- **Developers**: Integrate via REST; run Docker or local Django.

### 3.2 Personas (unchanged themes)

1. **Alex the Analyst** — Quarterly and annual views, comparisons, accuracy and speed.
2. **Sam the Student** — Search by name, simple exploration, export for assignments.
3. **Ivy the Investor** — Ticker-first flows; later: alerts and mobile-friendly views.

---

## 4. Features and requirements

### 4.1 Implementation status (March 2026)

**Backend (`src/`)**

- **Framework**: Python 3.12+, Django 5 or 6 (see `requirements.txt`), Django REST Framework.
- **Apps**: `warehouse` (Company, Filing, Fact, sections/tables, derived metrics, CRM staging, listed issuers, EDGAR sync state), `sec_edgar` (client, parsers, sync/ingest services, management commands), `public_data` (FRED series bundles and observations), `api` (v1 routes + legacy `/api/` alias).
- **SEC**: Submissions and company facts sync; HTM filing ingest; reference JSON under `data/reference/` (schemas, taxonomies, financial model, SIC reference, accounting map); bulk and ZIP loaders where implemented.
- **API surface (examples)**: `/api/v1/companies/`, filings, facts, sections, tables, derived metrics, peer groups, company metadata, SIC reference, health, series bundles and observations; actions such as sync submissions/facts and ingest HTM where exposed on viewsets.
- **Ops**: SQLite default; PostgreSQL via `DATABASE_URL`; Docker Compose (API, Postgres, optional Vite dev, nginx static UI, CI test profile); GitHub Actions CI.

**Frontend (`frontend/`)**

- **Stack**: React 19, TypeScript, Vite; dev proxy to Django API.
- **UI**: Dashboard and company-oriented flows (metadata, EDGAR summary, exploration) as implemented in the app shell—not yet full charting or AI chat.

**Data repo (`data/`)**

- Versioned **reference** JSON under `data/reference/`; **samples** under `data/samples/`; large proprietary exports in **`data/local/`** (gitignored; see `README.md`).

**Optional / peripheral**

- **Optional AI**: Leadership narrative analyzer (`warehouse/services/leadership_ai.py`, `analyze_leadership` command / `POST /companies/{id}/analyze-leadership/`) that extracts initiatives, verbatim quotes, and direction **strictly from ingested SEC filing excerpts** into `LeadershipAnalysis`. Gated behind `ENABLE_AI_ANALYSIS` (on by default, `AI_ANALYSIS_MODEL=claude-opus-5-5`; degrades to the `NoopAnalyzer` no-op unless the SDK and a credential exist), with the `anthropic` SDK as a lazy optional dependency (`requirements-ai.txt`)—not part of the core web API or PRD MVP for the Django app.

### 4.2 Roadmap: core product (from vision, not all built)

1. **Company search and selection**  
   Search by CIK, ticker, or name with autocomplete; results show name, ticker, CIK, industry/SIC where available. **Partially met** via API and UI patterns; polish and UX TBD.

2. **Data extraction**  
   10-K, 10-Q, 8-K, and other forms via submissions index and filing links; historical range; pagination. **Partially met** via sync and filing models; not all form types or UX filters are product-complete.

3. **Parsing and structure**  
   HTM parsing and XBRL fact ingestion into relational models; derived metrics and reference-driven KPI definitions. **Partially met**; full statement views (balance sheet / income / cash flow as polished reports) remain roadmap.

4. **Visualization and analysis**  
   Charts, multi-company compare, AI-generated summaries. **Future**; backend data supports stepping stones.

5. **Customization**  
   Filters by form type, date range, sections; tabular vs chart vs narrative views. **Future** (API filters exist in places; productized UI TBD).

### 4.3 Advanced / growth features (future)

- User accounts, favorites, history, dashboards.
- Export (CSV, PDF, Excel, JSON) and shareable report links.
- Alerts (new filings, thresholds).
- AI chat over retrieved facts and text (with citations).
- Collaboration (annotations, team sharing).
- Third-party enrichments (prices, news) behind explicit scope decisions.
- **Distributed extract storage** (spec: [`docs/distributed-storage.md`](docs/distributed-storage.md)): content-addressed raw EDGAR/FRED cache, revalidate-not-refetch pulls, local compressed backup, Kaggle clean snapshots.
- **Bonus — Kaggle inbound enrichment** (same spec): identify allowlisted public datasets, extract only new versions, enrich companies / industries / markets / economies as claims. EDGAR remains the identity and reported-financials source; Kaggle fills gaps (taxonomies, non-US macro, index membership) with provenance. Exercise, not MVP. Interactive app only at runtime; GitHub Pages gets the baked warehouse.

### 4.4 User flows (representative)

| Flow | Today | Target |
|------|--------|--------|
| Find company | API/UI search and metadata | Autocomplete + richer industry context |
| Sync EDGAR | Commands + API actions | One-click sync from UI with progress |
| Inspect facts | API + exploratory UI | Curated statement views and charts |
| CRM match | Staging + match commands | Guided UI workflow |
| Ask AI | Not in core web app | Chat grounded in facts and excerpts |

### 4.5 User stories (with rough status)

Format: *As a [user], I want [capability] so that [benefit].*

**Core**

1. **Alex** — Search by CIK, ticker, or name → **Partial** (API/backend; UI evolving).
2. **Sam** — Autocomplete search → **Planned** (polish).
3. **Ivy** — Fetch 10-Q / 10-K for a company → **Partial** (sync + filings; UX TBD).
4. **Alex** — AI parses filings into statements → **Future** (structured facts today; LLM narrative later).
5. **Sam** — Trends and ratios over time → **Partial** (facts/metrics; visualization TBD).
6. **Ivy** — Benchmarks and risk-style insights → **Future** (AI/analytics).

**Visualization and customization**

7. **Alex** — Interactive multi-company charts → **Future**.
8. **Sam** — Filter by form, date, section → **Partial** (API); **UI Planned**.
9. **Ivy** — Tabular / chart / narrative views → **Partial** / **Future**.
10. **Alex** — Side-by-side compare (e.g. up to 5 names) → **Future**.

**Advanced**

11–16. Accounts, export, alerts, AI chat, collaboration, third-party APIs → **Future** (see 4.3).

### 4.6 Proposed requirements

- **FR-ANL-001 — Core finance formulas (proposed, 2026-10-27).** The system provides the 20 standard valuation, profitability, liquidity and risk formulas (PV, FV, NPV, WACC, CAPM, EPS, P/E, D/E, ROE, ROA, ROI, current ratio, quick ratio, EBITDA, payback period, dividend yield, EV, interest coverage, Sharpe ratio, beta) as tested pure functions, and computes the ones derivable from XBRL facts (EPS, ROE, ROA, D/E, current, quick, EBITDA, interest coverage) per filing period as derived metrics. Formulas that need market prices or return series stay caller-supplied until price data is in scope (§4.3). Advances roadmap item 3 and user story 5. Feature: FREDGAR-009; detail: [`docs/finance-formulas.md`](docs/finance-formulas.md).
- **FR-OWN-001 — Institutional holdings (proposed, 2026-11-02).** The system parses 13F-HR information tables into holdings with provenance and reports each manager's positions and quarter-over-quarter changes (new, closed, increased, decreased), plus the institutional holders of a company. Feature: FREDGAR-010; issue [#110](https://github.com/bamr87/fredgar-ai/issues/110).
- **FR-ALR-001 — Watchlist and new-filing alerts (proposed, 2026-11-02).** A user can watch companies and form types and receives in-app alerts for new filings, detected by a scheduled, rate-limited, DB-first poll of submissions. Advances §4.3 Alerts. Feature: FREDGAR-011; issue [#111](https://github.com/bamr87/fredgar-ai/issues/111).
- **FR-MAC-001 — FRED transforms and vintages (proposed, 2026-11-02).** Series observations can be returned with FRED's standard unit transforms and frequency aggregation, and optionally as of a vintage date. Feature: FREDGAR-012; issue [#112](https://github.com/bamr87/fredgar-ai/issues/112).
- **FR-ANL-002 — Company metric vs macro overlay (proposed, 2026-11-02).** A company metric or fact can be charted against a FRED series on an aligned time axis with a correlation summary and CSV export. Advances roadmap item 4. Feature: FREDGAR-013; issue [#113](https://github.com/bamr87/fredgar-ai/issues/113).

### 4.7 EDGAR pipeline (absorbed from bamr87/edgar-pipeline)

The batch pipeline in [`edgar-pipeline/`](edgar-pipeline/) ingests public EDGAR filings and models them as a modern data stack in miniature that anyone can inspect and rerun: Dagster orchestration, dbt models on DuckDB and MLflow experiment tracking, with marts for this app (financial facts) and for bamr87/law-ai (filing text). It respects SEC fair access (§5.1, §5.2), carries provenance with every row, and never blends estimates into reported facts. It was the standalone repository bamr87/edgar-pipeline until 2026-12-03 ([ADR 0002](docs/adr/0002-absorb-edgar-pipeline.md)); its requirements FR1 to FR6 carry over below, and its features keep their ids (EDGP-NNN). The phases are the build order: build the earliest unserved requirement first.

- **FR-PIP-001 — Fair-access configuration (phase 1; was FR1, shipped).** A Python package with an EDGAR User-Agent config and tests: the User-Agent comes from `EDGAR_USER_AGENT` and must name a contact (an email address or a URL), and a CIK is validated before it becomes a submissions URL. Feature: EDGP-001.
- **FR-PIP-002 — Rate-limited submissions fetch (phase 1; was FR2).** Fetch company submissions JSON with rate limiting under SEC's cap of 10 requests per second. Whether it reuses this app's `sec_edgar` client is decided first (ADR 0002). Feature: EDGP-002; issue [bamr87/edgar-pipeline#12](https://github.com/bamr87/edgar-pipeline/issues/12).
- **FR-PIP-003 — Dagster assets (phase 2; was FR3).** Dagster assets for raw submissions and company facts. Feature: EDGP-003.
- **FR-PIP-004 — dbt on DuckDB (phase 2; was FR4).** A dbt project on DuckDB with staging and mart models. Feature: EDGP-004.
- **FR-PIP-005 — MLflow baseline (phase 3; was FR5).** An MLflow-tracked baseline model on filing features. Feature: EDGP-005.
- **FR-PIP-006 — Exported marts (phase 3; was FR6).** Export marts consumed by fredgar-ai and law-ai. Feature: EDGP-006.

Its non-functional requirements map onto §5: CI on every pull request (was NFR1) is §5.4, met by the `lint` and `edgar-pipeline` jobs in `ci.yml` (EDGP-007); configuration from environment variables only, with no committed secrets (was NFR2), is §5.2. Its autonomous `evolve` lane (was NFR3, never switched on) did not move: this repository declares no AI lanes.

### 4.8 jevv valuation toolkit (proposed)

`jevv/` is a Django-free subproject, built the way `edgar-pipeline/` is: its own `pyproject.toml`, source layout, pytest rootdir and CI job. It is a pure, standard-library library and command line for decision analysis. It values work with time value of money (NPV, XNPV, IRR, XIRR, discounted payback, profitability index, equivalent annual annuity), prioritises it with cost of delay (CD3, WSJF), expected value and value of information, scores it as a value vector with a Pareto filter and a weighted score, and measures flow velocity. The fleet's decision harness (JEV, in bamr87/bamr87) embeds a pinned snapshot of it; this repository holds the library and nothing that knows about the hub. It is advisory only (constitution §2).

- **FR-VAL-001 — Exact valuation (proposed, 2026-12-03).** The valuation functions use `Decimal` with a fixed context, reject float input, and agree with `finance_formulas.net_present_value` and with numpy-financial and pyxirr within a stated tolerance. Feature: FREDGAR-027.
- **FR-VAL-002 — Prioritisation models (proposed, 2026-12-03).** Cost of delay, CD3, WSJF, expected value and value of information are pure, versioned plugins with golden tests; the published CD3 example reproduces its totals. Feature: FREDGAR-028.
- **FR-VAL-003 — Unknown is not zero (proposed, 2026-12-03).** An unknown or missing input is returned and reported as unknown, never treated as zero, and an item with unknown inputs is listed with its reason. Feature: FREDGAR-029.
- **FR-VAL-004 — Deterministic output (proposed, 2026-12-03).** The same inputs, policy and model versions give byte-identical output; no timestamp, randomness or unordered iteration enters the result. Feature: FREDGAR-030.
- **FR-VAL-005 — Audit ledger and reconciliation (proposed, 2026-12-03).** An append-only, hash-chained ledger records every recommendation and, later, the realised outcome; a period closes and is never restated. Feature: FREDGAR-031.
- **NFR-VAL-001 — Pure and Django-free (proposed, 2026-12-03).** `jevv/` imports no Django, no `src/` module and no network client; a lint in its CI job fails the pull request otherwise.
- **NFR-VAL-002 — Advisory only (proposed, 2026-12-03).** Not investment advice; no path to orders, wallets, keys or paid APIs; never feeds `src/quant`.
- **NFR-VAL-003 — Zero spend (proposed, 2026-12-03).** No model call and no paid API anywhere in the `jevv` path.

---

## Feature catalog

<!-- features:start v1 · generated by bamr87/bamr87 tools/governance_lint.py prd-sync from features/features.yml — edit the catalog, then re-run; do not edit this table by hand -->
Every user-facing capability has a stable id in the feature catalog [`features/features.yml`](features/features.yml). Each entry names the PRD requirements it serves (`prd:`); the trace below is the reverse view.

| ID | Feature | Status | Where | Requirements |
| --- | --- | --- | --- | --- |
| [FREDGAR-001](features/features.yml) | SEC EDGAR sync and ingest | shipped | [`src/sec_edgar`](src/sec_edgar) · [`PRD.md`](PRD.md) | §4.1 |
| [FREDGAR-002](features/features.yml) | Financial data warehouse | shipped | [`src/warehouse`](src/warehouse) · [`PRD.md`](PRD.md) | §4.1 |
| [FREDGAR-003](features/features.yml) | REST API v1 | shipped | [`src/api`](src/api) · [`PRD.md`](PRD.md) | §4.1 |
| [FREDGAR-004](features/features.yml) | React dashboard | partial | [`frontend/src`](frontend/src) · [`PRD.md`](PRD.md) | §4.1 |
| [FREDGAR-005](features/features.yml) | Versioned reference data | shipped | [`data/reference`](data/reference) · [`PRD.md`](PRD.md) | §4.1 |
| [FREDGAR-006](features/features.yml) | Leadership narrative analyzer (optional AI) | shipped | [`src/warehouse/services/leadership_ai.py`](src/warehouse/services/leadership_ai.py) · [`PRD.md`](PRD.md) | §4.1 |
| [FREDGAR-007](features/features.yml) | Core product roadmap | planned | [`PRD.md`](PRD.md) | §4.2 |
| [FREDGAR-008](features/features.yml) | Advanced / growth features | planned | [`PRD.md`](PRD.md) | §4.3 |
| [FREDGAR-009](features/features.yml) | Core finance formulas and ratio metrics | shipped | [`src/warehouse/services/finance_formulas.py`](src/warehouse/services/finance_formulas.py) · [`docs/finance-formulas.md`](docs/finance-formulas.md) | FR-ANL-001 |
| [FREDGAR-010](features/features.yml) | Institutional holdings (13F) | planned | [`PRD.md`](PRD.md) | FR-OWN-001 |
| [FREDGAR-011](features/features.yml) | Watchlist and new-filing alerts | planned | [`PRD.md`](PRD.md) | FR-ALR-001 |
| [FREDGAR-012](features/features.yml) | FRED transforms and vintages | shipped | [`src/public_data/services/transforms.py`](src/public_data/services/transforms.py) · [`docs/api-and-cli.md`](docs/api-and-cli.md) | FR-MAC-001 |
| [FREDGAR-013](features/features.yml) | Company metric vs macro overlay | shipped | [`src/warehouse/services/macro_overlay.py`](src/warehouse/services/macro_overlay.py) · [`docs/api-and-cli.md`](docs/api-and-cli.md) | FR-ANL-002 |
| [FREDGAR-027](features/features.yml) | jevv valuation core | planned | [`PRD.md`](PRD.md) | FR-VAL-001 |
| [FREDGAR-028](features/features.yml) | jevv prioritisation models | planned | [`PRD.md`](PRD.md) | FR-VAL-002 |
| [FREDGAR-029](features/features.yml) | jevv value vectors | planned | [`PRD.md`](PRD.md) | FR-VAL-003 |
| [FREDGAR-030](features/features.yml) | jevv velocity math | planned | [`PRD.md`](PRD.md) | FR-VAL-004 |
| [FREDGAR-031](features/features.yml) | jevv audit ledger and reconciliation | planned | [`PRD.md`](PRD.md) | FR-VAL-005 |
| [EDGP-001](features/features.yml) | Python package with an EDGAR User-Agent config and tests | shipped | [`edgar-pipeline/src/edgar_pipeline/config.py`](edgar-pipeline/src/edgar_pipeline/config.py) · [`edgar-pipeline/README.md`](edgar-pipeline/README.md) | FR-PIP-001 |
| [EDGP-002](features/features.yml) | Fetch company submissions JSON with rate limiting (10 req/s cap) | planned | [`PRD.md`](PRD.md) | FR-PIP-002 |
| [EDGP-003](features/features.yml) | Dagster assets for raw submissions and company facts | planned | [`PRD.md`](PRD.md) | FR-PIP-003 |
| [EDGP-004](features/features.yml) | dbt project on DuckDB with staging and mart models | planned | [`PRD.md`](PRD.md) | FR-PIP-004 |
| [EDGP-005](features/features.yml) | MLflow-tracked baseline model on filing features | planned | [`PRD.md`](PRD.md) | FR-PIP-005 |
| [EDGP-006](features/features.yml) | Export marts consumed by fredgar-ai and law-ai | planned | [`PRD.md`](PRD.md) | FR-PIP-006 |
| [EDGP-007](features/features.yml) | CI gate for the EDGAR pipeline | shipped | [`.github/workflows/ci.yml`](.github/workflows/ci.yml) · [`edgar-pipeline/README.md`](edgar-pipeline/README.md) | §5.4 |
| [EDGP-008](features/features.yml) | Constitution missions (edgar-pipeline) | deprecated | [`docs/adr/0002-absorb-edgar-pipeline.md`](docs/adr/0002-absorb-edgar-pipeline.md) | §1.1 |

**Requirement → feature trace**

| Requirement | Features |
| --- | --- |
| §4.1 | FREDGAR-001, FREDGAR-002, FREDGAR-003, FREDGAR-004, FREDGAR-005, FREDGAR-006 |
| §4.2 | FREDGAR-007 |
| §4.3 | FREDGAR-008 |
| FR-ANL-001 | FREDGAR-009 |
| FR-OWN-001 | FREDGAR-010 |
| FR-ALR-001 | FREDGAR-011 |
| FR-MAC-001 | FREDGAR-012 |
| FR-ANL-002 | FREDGAR-013 |
| FR-VAL-001 | FREDGAR-027 |
| FR-VAL-002 | FREDGAR-028 |
| FR-VAL-003 | FREDGAR-029 |
| FR-VAL-004 | FREDGAR-030 |
| FR-VAL-005 | FREDGAR-031 |
| FR-PIP-001 | EDGP-001 |
| FR-PIP-002 | EDGP-002 |
| FR-PIP-003 | EDGP-003 |
| FR-PIP-004 | EDGP-004 |
| FR-PIP-005 | EDGP-005 |
| FR-PIP-006 | EDGP-006 |
| §5.4 | EDGP-007 |
| §1.1 | EDGP-008 |
<!-- features:end -->

## 5. Non-functional requirements

### 5.1 Performance

- API list/detail endpoints should stay responsive under normal single-user dev and modest concurrent load; define SLOs when a hosted tier exists.
- Heavy sync and bulk jobs are **asynchronous-friendly** (management commands, background work TBD for production).
- Respect **SEC rate limits** and identify callers with `User-Agent` (`USER_AGENT_EMAIL`).

### 5.2 Security and compliance

- HTTPS in production; strong `DJANGO_SECRET_KEY` when `DEBUG=false`.
- No authentication on the open-source default app; **add authn/z** before any multi-tenant or public SaaS.
- **SEC**: Follow [SEC fair access](https://www.sec.gov/os/webmaster-faq#code-support) guidance; cache politely.
- User data (if accounts are added): GDPR/CCPA considerations; audit logging for sensitive operations.

### 5.3 Usability

- Responsive, accessible UI over time (WCAG 2.1 as target for customer-facing builds).
- Clear errors (e.g. unknown CIK, sync failures) with actionable messages.

### 5.4 Reliability

- Migration discipline and automated checks in CI.
- Backups and HA for production Postgres when deployed—not prescribed for local dev defaults.

### 5.5 Technical stack (as implemented)

| Layer | Technology |
|-------|------------|
| Backend | Django 5+, Django REST Framework, Python 3.12+ |
| Frontend | React, TypeScript, Vite |
| Database | SQLite (default), PostgreSQL (`DATABASE_URL`) |
| SEC integration | Direct HTTP APIs, `sec_edgar` client and services |
| Macro data | FRED via `public_data` (optional `FRED_API_KEY`) |
| Quality | Ruff, pytest, pytest-django, coverage gates in CI |
| Containers | Dockerfile(s), Docker Compose, optional nginx for static UI |
| Optional AI | Anthropic SDK for the leadership narrative analyzer (`ENABLE_AI_ANALYSIS`, off by default) |
| Batch pipeline | `edgar-pipeline/` package: SEC fair-access config today; Dagster, dbt on DuckDB and MLflow planned (§4.7) |

---

## 6. Assumptions and dependencies

### 6.1 Assumptions

- SEC continues to offer **public data APIs** and bulk resources used by this repo.
- Maintainers can supply a valid **contact email** for `User-Agent`.
- Users of advanced features have basic finance and EDGAR literacy.

### 6.2 Dependencies

- **Runtime**: `requirements.txt`, `requirements-dev.txt`; Node.js for frontend build.
- **External**: `sec.gov` (and related); `fred.stlouisfed.org` when using FRED.
- **Reference assets**: JSON under `data/reference/` and `data/manifest.json` index.

---

## 7. Risks and mitigations

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| SEC API or policy changes | Medium | High | Abstract client; document env vars; monitor SEC developer updates. |
| Rate limiting / blocking | Medium | Medium | Backoff, caching, single descriptive User-Agent. |
| XBRL / form heterogeneity | High | Medium | Tests on sampled payloads; incremental parser coverage. |
| AI hallucination (when added) | Medium | High | Ground answers in retrieved facts; citations; human review for high-stakes use. |
| Scope creep (AI vs data platform) | Medium | Medium | Keep structured pipeline as source of truth; AI as optional layer. |

---

## 8. Appendix

### 8.1 Glossary

- **CIK**: Central Index Key (SEC company identifier).
- **EDGAR**: SEC Electronic Data Gathering, Analysis, and Retrieval system.
- **MD&A**: Management’s Discussion and Analysis.
- **XBRL**: eXtensible Business Reporting Language (structured tagging in filings).

### 8.2 References

- SEC EDGAR and [developer resources](https://www.sec.gov/edgar/sec-api-documentation).
- Repository **README.md** for commands, env vars, and layout.
- Additional notes under `docs/` (e.g. EDGAR API summaries).

---

This PRD is a **living document**. Update the **implementation status** section when major capabilities ship or pivot.
