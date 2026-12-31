# Tasks

## 1. Fixture data and shared helpers

- [x] 1.1 Copy the eight test-needed files (`hosts.txt`, `RemoteWorldInfo.xml`, `World/prefabs.xml`, `World/zones.json`, `World/spawnpoints.xml`, `World/map_info.xml`, `World/biomes.png`, and `Localization.csv`) from `example/` into `packages/poi-core/tests/fixtures/` preserving the `SavesLocal/91E3E5D969F86844BDFB8BFC950A350E/World/` layout; verify byte-for-byte equality with the originals and total fixture size under 1 MB.
- [x] 1.2 Add `packages/conftest.py` with session-scoped `fixture_saves_root`, `fixture_server`, and `fixture_localization` path fixtures, and add `copy_world_files(source_world, dest_dir)` in `packages/poi-core/tests/helpers.py`; verify `uv run pytest --fixtures packages` lists all three fixtures.

## 2. Test migration

- [x] 2.1 Update `packages/poi-core/tests/test_discovery.py`, `test_parsers.py`, `test_index.py`, and `test_world_map.py` to take the new conftest fixtures and `helpers.copy_world_files`, removing `FIXTURE_ROOT`/`FIXTURE_WORLD`/`FIXTURE_SERVER` example paths; verify `uv run pytest packages/poi-core/tests` passes with all existing assertions unchanged.
- [x] 2.2 Update `packages/poi-finder/tests/test_app.py` and `test_filtering.py` to take `fixture_saves_root`, `fixture_server`, and `fixture_localization`, removing example path globals; verify `uv run pytest packages/poi-finder/tests` passes standalone (confirming `packages/conftest.py` is loaded).

## 3. Example removal, license, and docs

- [x] 3.1 Remove `example/` from the working tree and git index with `git rm -r example`; verify the directory no longer exists and `git status --short` reports the deletions without touching git history.
- [x] 3.2 Add `LICENSE` at the repo root with the standard MIT text and `Copyright (c) 2026 POI Finder contributors`, and add `license = "MIT"` to `pyproject.toml`, `packages/poi-core/pyproject.toml`, and `packages/poi-finder/pyproject.toml`; verify `uv sync --all-packages` succeeds (or use `license = { text = "MIT" }` if the installed hatchling rejects the SPDX string).
- [x] 3.3 Update `README.md` to remove `example/` layout/run references, describe the self-contained test fixtures under `packages/poi-core/tests/fixtures/`, and add a License section pointing to `LICENSE`; remove the stale `(such as the `example/SavesLocal` fixture)` parenthetical in `openspec/specs/save-discovery/spec.md`; verify no `example/` references remain in `README.md` or `openspec/specs/`.

## 4. Integration verification

- [x] 4.1 Run `uv run pytest`, `uv run black --check .`, and `uv run poi-finder --root packages/poi-core/tests/fixtures/SavesLocal --list` with `example/` absent; verify all tests pass, formatting is clean, and the fixture server is listed.
- [x] 4.2 Search `packages/`, `README.md`, and `openspec/specs/` for `example/` or `copy-full-Localization.csv` references and verify zero matches; confirm `git status` shows only the intended fixture additions, test/doc/license edits, and `example/` deletions.
