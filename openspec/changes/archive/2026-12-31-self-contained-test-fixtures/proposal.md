# Proposal

## Why

The repository contains an `example/` directory with a real 7 Days to Die server save (~376 MB across 199 tracked files, including `dtm_processed.raw`, `newMap.zip`, and `copy-full-Localization.csv`) that the author does not want in git. The unit test suite depends on this folder for its fixture data, so `example/` cannot simply be deleted without breaking every test that reads save data or localization names.

## What Changes

- **BREAKING** Remove the `example/` directory from the working tree and git tracking (`git rm -r example`). Historical commits are left untouched; rewriting git history is out of scope.
- Move only the test-needed fixture files into the unit tests, under a shared fixture package in `packages/poi-core/tests/fixtures/` (accessible to both `poi-core` and `poi-finder` tests via a common helper), keeping the total fixture size small (~600 KB):
  - `SavesLocal/91E3E5D969F86844BDFB8BFC950A350E/hosts.txt` and `RemoteWorldInfo.xml`
  - `SavesLocal/91E3E5D969F86844BDFB8BFC950A350E/World/prefabs.xml`, `zones.json`, `spawnpoints.xml`, `map_info.xml`, and `biomes.png`
  - `Localization.csv` (small real-format extract with `army_camp_07` → `Fort Rush`)
- Update all tests that currently resolve `../../.. / example / SavesLocal` or `example / Localization.csv` to use the in-repo test fixture location; no assertions or production code behavior change.
- Add an MIT `LICENSE` file at the repository root with `Copyright (c) 2026 POI Finder contributors` and declare the license in the `pyproject.toml` manifests.
- Update `README.md` to remove `example/` instructions and describe self-contained test fixtures, and remove the stale `example/SavesLocal` parenthetical from `openspec/specs/save-discovery/spec.md`.

## Capabilities

### New Capabilities
None.

### Modified Capabilities
None. This change does not alter application behavior; it relocates test data, removes an untracked-for-release example save, and adds licensing/docs. `skip_specs: true` is set in `.openspec.yaml`.

## Impact

- Test files: `packages/poi-core/tests/test_discovery.py`, `test_parsers.py`, `test_index.py`, `test_world_map.py`; `packages/poi-finder/tests/test_app.py`, `test_filtering.py`.
- New shared test fixture files/helper under `packages/poi-core/tests/`.
- Deleted: `example/` (all 199 tracked files), including `copy-full-Localization.csv` and large binary save artifacts.
- Documentation/metadata: `README.md`, `openspec/specs/save-discovery/spec.md` (example reference only), `LICENSE`, `pyproject.toml` manifests.
- Verification: `uv run pytest` must pass with no `example/` directory present; `uv run black --check .` and the PyInstaller build script remain unaffected.
