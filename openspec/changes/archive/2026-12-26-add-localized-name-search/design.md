# Design

## Context

See proposal.md – Why. Current state: `poi_core` parses save files into `PoiRecord(name, category, x, y, z)` with a per-server, mtime-based index cache (`index.py`); `poi_finder.filtering.filter_records` matches only `r.name.lower()`; `app.py` is a Tkinter app with a `--root` CLI flag. There is no localization data handling today.

## Goals / Non-Goals

**Goals:**
- Localized-name search that degrades gracefully when `Localization.csv` is absent or declined.
- Localization loading kept out of the GUI so prompt flow is testable headlessly.
- Reuse the existing cache pattern (path + mtime) for the localization map.

**Non-Goals:**
- Translating zone/spawn names (zones.json display names are already user-facing; spawnpoints have no localized name).
- Exporting localized names into the CSV export (export columns stay name, category, x, y, z with raw names).
- Re-enabling localization mid-session via a new GUI control (out of scope for this change; a path given at startup is enough).

## Decisions

- **Parse with stdlib `csv.reader`, positionally.** The real `Localization.csv` header is `Key,File,Type,UsedInMainMenu,NoTranslate,KeepLoaded,english,Context / Alternate Text,german,...` (verified against an extract copied from the game file, in `example/Localization.csv`). Key = column index 0 lowercased; display name = column index 6 (`english`). The header row is detected by `Key` in col 0 and `english` in col 6 and skipped; rows shorter than 7 columns, keys, or names that are empty are skipped. The file ships with a BOM, so open with `utf-8-sig`. Header-name lookup (DictReader on `note`/`server`/`english`) was rejected: the original format assumption was wrong, and positional columns match the real file.
- **New module `poi_core.localization`** exposing `load_localization(path) -> LocalizationMap` (lowercase key → display name) and `default_localization_path()`. Mirrors `discovery.default_root()`/`build_index()` shapes so tests follow the existing pattern. Header layout resolved during implementation against the real-file extract in `example/Localization.csv`.
- **Startup prompt lives in `app.py`, path resolution injected.** `PoiFinderApp` takes an optional `localization_path` argument; `main()` checks the default path, and when missing calls `filedialog.askopenfilename(message="Please select 7D2D config data path")`. Cancel → `messagebox.showinfo` with "no path selected, search by localised named disabled" and localization stays off. Injecting the path keeps the app smoke-testable headlessly, as the existing tests do.
- **Filtering extended, not rewritten.** `filter_records` gains an optional `localization` mapping; a record matches when `needle` is in `name.lower()` **or** in `localized(name).lower()`. Records render with a `display_name` (localized when present, raw otherwise). Extending the signature keeps all existing filter tests green.
- **Encoding:** open with `encoding="utf-8-sig"` (the game file ships with a BOM).

## Risks / Trade-offs

- [Column layout differs between game versions] → positional columns verified against the real file (`Key` col 0, `english` col 6); short rows are skipped, so an unexpected layout yields no mapping and localized search stays off rather than crashing.
- [10k+ rows parsed at startup] → single CSV pass into a dict, cached by mtime; negligible for Tkinter startup.
- [User picks a folder instead of the file] → treat a directory by appending `Data/Config/Localization.csv` when present, else report the file issue.
