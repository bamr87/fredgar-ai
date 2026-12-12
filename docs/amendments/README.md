<!-- kit: governance v0.1.1 -->
# Amendments — fredgar-ai

> The append-only log of changes to [the constitution](../constitution.md), one numbered record per amendment.

Process: constitution § 8.

- File name: `NNNN-kebab-slug.md`, next free number, never reused. Copy [0000-template.md](0000-template.md).
- Status: `proposed` → `ratified` (PR merged) | `rejected` | `withdrawn` | `superseded`.
- Validate: `python3 <bamr87/bamr87>/tools/governance_lint.py check .`

| # | Title | Status | Affects |
| --- | --- | --- | --- |
| [0001](0001-ratify-constitution.md) | Ratify the constitution | ratified on merge | whole constitution |
| [0002](0002-mission-statement.md) | Missions | ratified | constitution §1; PRD §1.1, §1.5 |
| [0004](0004-jevv-valuation-toolkit.md) | A Django-free valuation toolkit (jevv) joins the repository, advisory only | proposed | constitution §2 (two invariants); PRD §1.3, §1.4, §4.8; FREDGAR-027 to FREDGAR-031; FR-VAL-001 to FR-VAL-005, NFR-VAL-001 to NFR-VAL-003 |
