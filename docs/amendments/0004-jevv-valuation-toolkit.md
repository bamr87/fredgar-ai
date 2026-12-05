<!-- kit: governance v0.1.0 -->
# 0004 — A Django-free valuation toolkit (jevv) joins the repository, advisory only

- **Status:** proposed
- **Date:** 2026-12-03
- **Proposed by:** Grok Bot (agent), at the maintainer's request (2026-12-03: a new `jevv` idea, then "maybe jevv can be part of fredgar-ai", then picks 1 to 4)
- **Ratified by:**
- **Affects:** constitution §2 (two invariants added); PRD §1.3 (one in-scope sentence), §1.4 (version 2.5), §4.8 (new); features `FREDGAR-027` to `FREDGAR-031`; requirements `FR-VAL-001` to `FR-VAL-005` and `NFR-VAL-001` to `NFR-VAL-003`
- **Supersedes:** none (the §1.3 out-of-scope line, "real-time trading, brokerage integration, custom model training", is not changed)
- **Related:** [PRD.md](../../PRD.md) §1.3; [docs/finance-formulas.md](../finance-formulas.md) (FREDGAR-009); [ADR 0002](../adr/0002-absorb-edgar-pipeline.md) (the Django-free subproject precedent, `edgar-pipeline/`); amendment [0002](0002-mission-statement.md) (missions); the hub amendment `jevv-value-layer` in bamr87/bamr87 (proposed separately; it governs how the hub uses this library)

## Context

The fleet's decision harness (JEV, in the hub bamr87/bamr87) needs a common unit for "what is this work worth, what does waiting cost, and how fast is value landing". That unit is built from standard financial models: discounted cash flow (NPV, XNPV, IRR, payback, profitability index, equivalent annual annuity), cost of delay (CD3, WSJF), expected value and value of information, a value vector with a Pareto filter, and flow velocity. The maintainer asked for it to live here because this repository is the fleet's home for financial tools, and decided on 2026-12-03 that the whole pure library goes here, with the fleet-specific code staying in the hub.

The fit is partial and this amendment says so. A Decimal valuation library is a financial tool and extends FREDGAR-009, whose formulas for NPV and payback today only take caller-supplied inputs. Ranking GitHub issues, JEV tier advice and measuring agent velocity are not public financial facts, so none of that comes here. The library therefore knows nothing about the hub, GitHub or this repository's Django code.

The repository already has the pattern: `edgar-pipeline/` is a Django-free Python subproject with its own `pyproject.toml`, source layout, pytest rootdir and Ruff settings (ADR 0002). `jevv/` follows it. It is a subproject and not an app under `src/`, because `src/` is the Django project root and is on the import path, and a pure package there would invite coupling.

This is not trading and not market data. It does not need the scope change the quant stack plan (GB-16) proposes. It does not touch the §1.3 trading exclusion.

## Amendment

1. In `PRD.md` §1.3, add to the **In scope (vision)** row: "a Django-free valuation toolkit for decision analysis (`jevv/`): time value of money, value vectors and velocity, advisory only". Leave the **Out of scope (near term)** row as written.
2. Add two invariants to `docs/constitution.md` §2:

> - `jevv/` is a Django-free subproject: it imports no Django, no module under `src/` and no network client, reads and writes only paths its caller passes, uses exact `Decimal` arithmetic with a fixed context and treats an unknown input as unknown, never as zero. A lint in the `jevv` CI job enforces the imports. Nothing under `src/` imports `jevv`. _(amendment 0004)_
> - `jevv` is advisory decision analysis. It is not investment advice, it has no path to orders, wallets, keys or paid APIs, its output is never blended with reported financial facts or published as one, and it never feeds `src/quant` or any trading path. A change to any of these lines is a constitutional amendment. _(amendment 0004)_

3. Add `PRD.md` §4.8, "jevv valuation toolkit", with the requirements `FR-VAL-001` to `FR-VAL-005` and `NFR-VAL-001` to `NFR-VAL-003`, all marked proposed, and bump the PRD version to 2.5.
4. Add the five features `FREDGAR-027` to `FREDGAR-031` to `features/features.yml`, status `planned`, and regenerate the PRD feature block with `governance_lint.py prd-sync`.

### What this amendment does not do

It adds no code, no `jevv/` directory, no CI job and no dependency; those are Claude Code's work after ratification (hub constitution §26). It does not change `AGENTS.md` (its layout table gets a `jevv/` row in the first implementation PR). It does not decide how the hub consumes the library; that is the hub amendment's vendored-snapshot rule. It creates no repository.

## Consequences

- Agents and reviewers judge new `jevv/` work against these invariants and against the missions in §1: the library is a tool for builders (mission 1), reproducible and auditable (mission 2). Fleet-specific code proposed for this repository is out of scope and belongs in the hub.
- The first implementation issue adds the `jevv/` subproject, its `jevv` CI job with the import lint, an ADR with the build-versus-adopt record, and the `AGENTS.md` layout row.
- `FREDGAR-009` (`finance_formulas.py`) is untouched. A parity test keeps it and `jevv`'s NPV honest; a later amendment or ADR could have one delegate to the other.
- Numbering: this record is `0004` because `0003` is reserved by the quant stack plan (GB-16), which is not filed. If GB-16 is still unfiled when this PR opens and the maintainer prefers no gap, rename this record `0003` and give GB-16 `0004`; the maintainer decides. Feature ids `FREDGAR-027` onward leave `FREDGAR-014` to `FREDGAR-026` for GB-16 and GB-26 and are provisional until merge order is known. ADR numbers are assigned when the ADR is filed (`0002` is taken by the edgar-pipeline absorption).
- Amendment `0002`'s record should read `ratified` before this PR is opened (its PR, #153, merged on 2026-11-18); a separate small PR does that.

## Needs the maintainer's ratification beyond the merge

- Merging this PR ratifies the scope sentence and the two invariants. Nothing is built until Claude Code is dispatched.
- The hub amendment `jevv-value-layer` is a separate PR in bamr87/bamr87 and is ratified only by its own merge.
- Whether `FREDGAR-027` onward and the `VAL` requirement area are acceptable, and the `0003` versus `0004` choice above.
- Test-only dependencies in this repository's CI (numpy-financial, pyxirr, paretoset, hypothesis, as dev extras) are not decided here; the first implementation issue asks.

## Alternatives considered

- **Everything in the hub.** Avoids a second governance surface, and stays documented as the fallback in the jevv plan. Not chosen because the maintainer chose to put the pure library next to the repository's financial tools and the code boundary is the same either way.
- **A Django app `src/jevv`.** Rejected: it would put the library on the Django import path and tie it to `warehouse`, and the hub could not vendor it without Django.
- **Inside `src/quant` (GB-16).** Rejected: it would pull Polars, DuckDB and NautilusTrader into a library that needs only the standard library, and it would link a fleet decision tool to a trading research package.
- **A new repository.** Rejected for now: the account is at or over the cap of 42 (hub constitution §22), and nothing here needs a repository of its own.
