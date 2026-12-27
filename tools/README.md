# fredgar-ai tools

> Operator scripts for this repository — the generated-reference builder, the docs index, the static-site asset sync and the markdown prose gate. Nothing here ships to users.

| Where | What |
| --- | --- |
| [`gen_reference.py`](gen_reference.py) | Generates `docs/reference/api-routes.md` (from the DRF router) and `docs/reference/management-commands.md` (from each command's `help` and options); `--write` or `--check`. Needs the Python requirements installed. |
| [`docs_index.py`](docs_index.py) | Regenerates the `docs/README.md` index from each document's summary line (`--write`, `--check`, `--lint`). Vendored byte-identical from the bamr87 hub — never edit it here. |
| [`sync_site_assets.py`](sync_site_assets.py) | Copies the app's stylesheet and favicon into the static mirror's assets; `--write` or `--check`. Run it after editing `frontend/src/index.css`. |
| [`unwrap-prose.py`](unwrap-prose.py) | Joins soft-wrapped prose lines so each Markdown paragraph is one line (`--check`, `--write`). Vendored from the bamr87 hub — never edit it here. Run it as `make prose` / `make prose-fix` (what CI's `markdown-oneline` job runs), which pass the Makefile's `PROSE_EXCLUDES`: `CHANGELOG.md` is excluded because release-please writes it and would overwrite any reflow, and `SCHEMA.md` because the schema kit owns its layout. A bare `--check` fails on `CHANGELOG.md`, and a bare `--write` would hand-edit it. |
