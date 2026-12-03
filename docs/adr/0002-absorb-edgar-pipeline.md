# ADR 0002 — Absorb bamr87/edgar-pipeline as the edgar-pipeline/ subproject

- **Status**: accepted
- **Date**: 2026-12-03
- **Deciders**: Amr (maintainer), who asked for the whole repository to move into fredgar-ai
- **Related**: [bamr87/edgar-pipeline](https://github.com/bamr87/edgar-pipeline); the hub's consolidation recipe, [bamr87/bamr87 docs/CONSOLIDATION.md](https://github.com/bamr87/bamr87/blob/main/docs/CONSOLIDATION.md); [PRD §4.7](../../PRD.md#47-edgar-pipeline-absorbed-from-bamr87edgar-pipeline)

## Context

bamr87/edgar-pipeline was created on 2026-10-28 as the fleet's upstream EDGAR data source for fredgar-ai (financial facts) and bamr87/law-ai (filing text): a modern data stack in miniature, with Dagster orchestration, dbt models on DuckDB and MLflow experiments. In five weeks it shipped one module, its SEC fair-access settings (`config.py`, 19 tests), and the fleet's governance kit. Its own ingest, Dagster, dbt, MLflow and export features (EDGP-002 to EDGP-006) were all still planned, with 13 open issues and 2 open pull requests.

fredgar-ai already does much of what that plan's first phase describes. `SecEdgarClient` sends a contact User-Agent and retries with backoff, submissions and company facts sync DB-first through `EdgarSecPayload`, and the bulk loaders read SEC's nightly archives. Keeping two repositories for one concern costs two CI pipelines, two sets of credentials and kit fan-outs, and two registry rows, and it invites building the rate-limited submissions fetch (EDGP-002) a second time. The hub consolidates pairs like this by merging the source into the target with its full history.

## Decision

1. **Import with history.** edgar-pipeline's `main` at `123956f` was rewritten with `git filter-repo --to-subdirectory-filter edgar-pipeline` and merged here with `--allow-unrelated-histories`, so `git log` and `git blame` work under `edgar-pipeline/`. Bare issue references in its commit messages were rewritten to `bamr87/edgar-pipeline#N`, so they still point at the original repository and its `Closes #N` lines cannot close this repository's issues. It had no tags or releases. **The pull request that carries the import is merged with a merge commit, never a squash**: a squash keeps the tree and drops the history from `main`.
2. **A subproject, not an app.** `edgar-pipeline/` stays its own Python package (`edgar-pipeline`, src layout, extras `dev` and `orchestration`) with its own pytest rootdir, so its tests never load the Django settings. Ruff checks it under this repository's rules (`extend = "../pyproject.toml"`). CI's `lint` job covers it, a new `edgar-pipeline` job runs its tests, and `make pipeline` runs them locally. Nothing in `src/` imports it, and the `orchestration` dependencies stay out of `requirements.txt`.
3. **Only the product moves.** The import keeps the package, its tests, `pyproject.toml`, `requirements-dev.txt`, `.env.example`, `.gitignore` and a rewritten `README.md`. The same pull request removes what configured the standalone repository and now has a root counterpart here:
   - its six workflows, all thin callers of fleet workflows (`ci`, `claude`, `conformance`, `markdown-oneline`, `pr-review`, `evolve`), and the rest of `.github/`;
   - `.claude/`, `fleet.manifest.yml` and `_data/ai.yml`, which declared its AI lanes;
   - the vendored `tools/unwrap-prose.py`, plus `.editorconfig` and `LICENSE`, both identical to the root files;
   - `CHANGELOG.md`, a release-please stub;
   - `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `SECURITY.md`, `AGENTS.md` and `CLAUDE.md`;
   - `docs/`: its constitution, two amendments, ADR 0001 and the docs index;
   - `PRD.md` and `features/features.yml`, which move as described in point 4.

   Every removed file stays in the imported history (`git log --diff-filter=D -- edgar-pipeline/` lists them) and in the original repository.
4. **Governance moves into this repository's documents.** Its requirements FR1 to FR6 become FR-PIP-001 to FR-PIP-006 in PRD §4.7. Its features keep their ids, EDGP-001 to EDGP-008, in `features/features.yml`, because ids are stable. EDGP-007 (its CI gate) now names this repository's CI. EDGP-008 (its constitution's missions) is deprecated, since this repository's constitution governs the pipeline now. Its NFR2 (configuration from the environment, no committed secrets) is §5.2. Its `evolve` lane, never switched on, is not carried over, because this repository declares no AI lanes.
5. **The original repository closes once this lands.** After the merge, its open issues are transferred here; their EDGP and FR references still resolve through this ADR and PRD §4.7. Its two open pull requests (bamr87/edgar-pipeline#23 and #24) are closed with a pointer, or re-opened here from their rewritten branches. The maintainer then archives it. The hub retires its submodule and registry row in a pull request of its own.

## Consequences

**Positive**

- One repository, one CI and one backlog for EDGAR data. The pipeline sits next to the client, cache and warehouse it overlaps, so the open build-or-reuse question (bamr87/edgar-pipeline#18) is answered in one place.
- `git log` and `git blame` keep the pipeline's history at its new path, and the original repository stays readable once archived.

**Negative**

- Two SEC User-Agent settings now live in one repository. The Django app reads `USER_AGENT_EMAIL` (overridable per request with the `X-Sec-User-Agent-Email` header), and the pipeline reads `EDGAR_USER_AGENT`. They should become one when the pipeline makes its first SEC request (EDGP-002), together with the decision on reusing `sec_edgar`'s client.
- The package still declares Python 3.11+, but CI tests it only on 3.12, this repository's version.
- release-please versions only the root package, so `edgar-pipeline` stays at 0.1.0 until it gets a release component of its own.
- This repository's mission (constitution §1) does not yet name two of the pipeline's: a reproducible, rerunnable data stack, and feeding law-ai. Adding them is a constitution amendment, which this ADR does not propose.

## Alternatives considered

- **Copy the files without history.** Loses `git log` and `git blame` for the pipeline, and departs from the hub's recipe for every earlier consolidation.
- **Fold `edgar_pipeline` into `src/` as a Django app now.** That would force the design question (reuse `sec_edgar` and the warehouse models, or keep DuckDB marts) before the build-or-adopt ADR answers it. It can still be done later from the subdirectory.
- **Keep the separate repository and treat fredgar-ai as a consumer.** That is the status quo: two homes for one concern.
- **Keep the imported constitution, amendments and agent guide under `edgar-pipeline/`.** Two constitutions in one repository would each claim precedence over changes to it.

## Supersedes / Superseded by

- Supersedes: none
- Superseded by: none
