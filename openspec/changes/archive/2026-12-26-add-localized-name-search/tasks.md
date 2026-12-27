# Tasks

## 1. Localization core (poi_core)

- [x] 1.1 Add `poi_core/localization.py` with `default_localization_path()` (ProgramFiles(x86) Steam path) and verify tests cover found/missing default
- [x] 1.2 Implement `load_localization(path)` parsing `Localization.csv` with stdlib `csv` (utf-8-sig, header-based `note`→`server`/`english` mapping, malformed rows skipped, issues reported) and verify tests against a fixture CSV covering quoted fields, missing `server` column, and an invalid file
- [x] 1.3 Cache the loaded map by path + mtime, mirroring `build_index` behavior, and verify a cache test shows reuse and refresh on modification

## 2. Filtering and display (poi-finder)

- [x] 2.1 Extend `filter_records` with an optional localization mapping so a query matches raw name OR localized name (case-insensitive), and verify new filter tests plus all existing filter tests pass
- [x] 2.2 Add display-name resolution (localized when present, raw otherwise) used for result rows, and verify tests assert localized display for mapped POIs and raw name when localization is off

## 3. GUI startup flow (poi-finder app)

- [x] 3.1 Wire startup localization: use default file when present; when missing show prompt "Please select 7D2D config data path" via injected path selector, and verify headless app tests for default-found, user-selects-path, and cancel branches
- [x] 3.2 On cancel/no path show "no path selected, search by localised named disabled" and keep raw-name search working, and verify a headless test asserts disabled state and raw search still returns results
- [x] 3.3 Add `--localization <path>` CLI flag for non-interactive runs and verify `--list`-style smoke run accepts it

## 4. Integration check

- [x] 4.1 Run full pytest suite, `black .`, and `uv sync`, and verify the `example/SavesLocal` fixture server searches by a localized name from a fixture Localization.csv, with export and copy behavior unchanged

## 5. Real file format fix (extract copied from the actual game file)

- [x] 5.1 Re-parse `Localization.csv` positionally: key = column 0, display name = `english` column (index 6); skip the `Key,File,Type,...` header row, short rows, and empty names, and verify tests with a real-format fixture covering header skip, quoted fields, extract-without-header, and no-usable-rows
- [x] 5.2 Update the spec, design, and all test fixtures to the real layout, add the `army_camp_07` row to `example/Localization.csv`, and verify the full suite passes with the table showing the localized display name

## Workflow follow-up

- Archive the change (with spec sync) after implementation passes review.
