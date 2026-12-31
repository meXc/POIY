# Design

## Context

See `proposal.md` for motivation. Current state relevant to the approach:

- Six test modules resolve fixture data through `Path(__file__).resolve().parents[3] / "example" / ...`: `packages/poi-core/tests/test_discovery.py`, `test_parsers.py`, `test_index.py` (via `from test_parsers import FIXTURE_WORLD, copy_world_files`), `test_world_map.py`, and `packages/poi-finder/tests/test_app.py`, `test_filtering.py`.
- Only eight small files under `example/SavesLocal/91E3E5D969F86844BDFB8BFC950A350E/` plus `example/Localization.csv` are read by tests (~600 KB total). Large files such as `World/dtm_processed.raw` (210 MB), `World/newMap.zip` (151 MB), `Player/` (6 MB), and `copy-full-Localization.csv` (17 MB) are unused.
- Tests assert on real save contents (`> 5000` prefabs, `army_camp_07` at `(3177, 31, 3648)`, Rostock/Hamburg zone centers, 12 spawnpoints, `Fort Rush` localization, `biomes.png` rendering, `10240,10240` heightmap size), so preserving the exact small fixture files keeps all assertions valid without rewriting tests.
- `pyproject.toml` sets `testpaths = ["packages"]`; pytest collects both `packages/poi-core/tests` and `packages/poi-finder/tests`.

## Goals / Non-Goals

**Goals:**
- Make `uv run pytest` pass with no `example/` directory anywhere on disk.
- Share one copy of the fixture data across both workspace packages, with a single place to update fixture paths.
- Keep the fixture tree small and deterministic (read-only input files, no generated data committed).
- Provide a standard MIT `LICENSE` at the repository root and reflect it in project metadata/docs.

**Non-Goals:**
- Rewriting git history to purge `example/` blobs from older commits (explicitly out of scope per user decision).
- Changing application code, parsing behavior, or test assertions.
- Generating synthetic replacements for the real `prefabs.xml` / `biomes.png` fixtures.

## Decisions

### 1. Shared fixture tree under `packages/poi-core/tests/fixtures/`

Store the exact needed files in a single read-only tree:

```
packages/poi-core/tests/fixtures/
  Localization.csv
  SavesLocal/91E3E5D969F86844BDFB8BFC950A350E/
    hosts.txt
    RemoteWorldInfo.xml
    World/
      biomes.png
      map_info.xml
      prefabs.xml
      spawnpoints.xml
      zones.json
```

Rationale: one ~600 KB copy avoids duplicating `prefabs.xml`/`biomes.png` in `packages/poi-finder/tests`, and the directory lives alongside the unit tests rather than at the repo root. Alternatives considered: (a) per-package fixture copies — duplicates 600 KB and drifts; (b) a top-level `tests/fixtures/` directory — adds a third test root outside the packages and requires `testpaths` changes; (c) generating minimal XML/JSON fixtures — would require rewriting count/coordinate assertions and lose coverage of real save shapes.

### 2. Expose fixture paths via `packages/conftest.py`

Define session-scoped pytest fixtures in `packages/conftest.py` (an ancestor of every collected test path, so it loads for both packages regardless of invocation):

- `fixture_saves_root` → `.../fixtures/SavesLocal`
- `fixture_server` → `.../fixtures/SavesLocal/91E3E5D969F86844BDFB8BFC950A350E`
- `fixture_localization` → `.../fixtures/Localization.csv`

Tests take these as parameters instead of hard-coding `parents[3] / "example"`. Module-level `FIXTURE_ROOT` / `FIXTURE_SERVER` / `FIXTURE_LOCALIZATION` constants are removed. In `test_app.py`, the `app` fixture takes `fixture_saves_root`; in `test_filtering.py`, the module-scoped `fixture_records` takes `fixture_server`.

Rationale: `pytest` always loads `packages/conftest.py`, so `poi-finder` tests can use the `poi-core`-owned fixture tree without fragile cross-package imports or `sys.path` manipulation (`parents[3]` indexing also breaks if the directory depth changes). Alternative considered: importing a helper module from `poi-core/tests` — fails when running `pytest packages/poi-finder/tests` in isolation.

### 3. Move `copy_world_files` to a local test helper

`test_index.py` currently imports `FIXTURE_WORLD` and `copy_world_files` from `test_parsers`. Keep the copy helper in `packages/poi-core/tests/helpers.py` with signature `copy_world_files(source_world: Path, dest_dir: Path) -> Path`, imported only within `poi-core/tests` (same directory, always on `sys.path` when those tests are collected). Tests pass `fixture_server / "World"` as `source_world`.

### 4. Delete `example/` from git tracking

Use `git rm -r example` (not just a filesystem delete) so the 199 tracked files are staged for removal from HEAD. Historical commits keep their blobs; no `filter-repo`/`filter-branch` rewrite.

### 5. MIT license and metadata

Add `LICENSE` at the repo root with the standard MIT text and `Copyright (c) 2026 POI Finder contributors`. Add `license = "MIT"` (PEP 639 SPDX expression) to the root workspace `pyproject.toml` and both package manifests; verify build tooling accepts it and fall back to `license = { text = "MIT" }` if the installed hatchling version rejects the expression. Document the license in `README.md`.

### 6. Docs cleanup

Update `README.md`: remove `example/SavesLocal/` from the workspace layout, use generic `--root <saves folder>` examples, state that tests run against self-contained fixtures in `packages/poi-core/tests/fixtures/`, and add a License section. In `openspec/specs/save-discovery/spec.md`, remove the stale `(such as the `example/SavesLocal` fixture)` parenthetical from the "Configurable saves root" requirement without altering its behavior.

## Risks / Trade-offs

- **[Risk] Fixture copy misses a file used by a test** → Grep all `packages/` for `example` references after removal and run the full `uv run pytest` suite with `example/` deleted; CI/developers get the same check on a clean checkout.
- **[Risk] `pytest` fixture scoping breaks module-level/imported fixture constants** → Replace all six modules' path globals with `conftest.py` fixtures and `helpers.copy_world_files`; verify both `uv run pytest` and per-file runs (e.g. `uv run pytest packages/poi-finder/tests/test_app.py`).
- **[Risk] `license = "MIT"` expression incompatible with installed hatchling/uv** → Verify with `uv sync --all-packages`; use the legacy table form if needed.
- **[Trade-off] Historical blobs remain in git history** → Accepted per user decision; can be purged later with a history rewrite if desired.
- **[Trade-off] `poi-finder` tests depend on `poi-core` test fixtures directory** → Both packages live in the same uv workspace and are always tested together (`testpaths = ["packages"]`); `packages/conftest.py` guarantees availability.
