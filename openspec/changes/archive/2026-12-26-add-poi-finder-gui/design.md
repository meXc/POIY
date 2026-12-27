# Design

## Context

Greenfield project: no code exists yet. The only existing assets are the example fixture `example/SavesLocal/91E3E5D969F86844BDFB8BFC950A350E` (a typical server save folder) and the observed file shapes: `hosts.txt` (single line `ip:port`), `RemoteWorldInfo.xml` (attributes `gameName`, `worldName`), `World/prefabs.xml` (~5,500 `<decoration>` entries), `World/zones.json` (JSON array of zones with `Name`, `Active`, `Corner1`, `Corner2`), `World/spawnpoints.xml` (`<spawnpoint position="x,y,z" rotation="...">`). Target platform is Windows; saves live under `%APPDATA%\7DaysToDie\Saves`.

## Goals / Non-Goals

**Goals:**
- Fast, responsive GUI over a ~5,000-POI world without third-party GUI dependencies.
- Deterministic, well-tested parsing (pytest against the example fixture).
- Clean package boundaries so parsing logic is testable without a GUI.

**Non-Goals:**
- Rendering the in-game map images (`biomes.png`, `splat*.png`, `newMap.zip`) — coordinate list only.
- Parsing the binary `Player/*.7rm` region files.
- Modifying save data, running a server, multiplayer features.
- Web/SaaS deployment; single-user desktop tool.

## Decisions

### uv workspace with two packages
The repo is a uv workspace: a root `pyproject.toml` declaring `[tool.uv.workspace]` with members `packages/poi-core` (parsing, indexing, server discovery, data models) and `packages/poi-finder` (Tkinter GUI app, depends on `poi-core`). The root has a `dev` dependency group with `pytest` and `black`. Rationale: the user asked for uv workspace/projects; a core library package keeps parsing testable headless, and workspace layout shares one lockfile and env. Alternative considered: single package — rejected because the GUI would force a Tkinter import in parsing tests and blur module boundaries.

### Tkinter for the GUI
Use standard-library Tkinter (`ttk` widgets, `ttk.Treeview` for the results table). Alternatives: PySide6/PyQt (richer widgets, licensing/size overhead) and Fyne/web UIs (extra toolchain). Tkinter ships with Python on Windows, keeps `uv run poi-finder` dependency-free, and search over 5,000 rows is trivially fast in Python, so no heavy widget toolkit is needed.

### Parsing with stdlib
`xml.etree.ElementTree` for `prefabs.xml`/`spawnpoints.xml` (they are plain XML; 7DtD writes them unescaped), `json` for `zones.json`. City position = midpoint of `Corner1`/`Corner2`. Prefab rotation is kept in the record for display. No custom binary parsing.

### Data model
A frozen `dataclass PoiRecord(name, category, x, y, z, rotation)` in `poi-core`; category is one of `prefab`, `city`, `spawn`. POI lookup = list comprehension over the server's index — no external index structures needed at this size.

### Cache keyed by file fingerprint
Per-server index cached in memory as `dict[server_dir -> index]`. Each source file contributes a fingerprint `(mtime_ns, size)`; on server (re)selection, a changed fingerprint triggers a re-parse of only that file's contribution. This satisfies "refresh on change" cheaply without file watchers. Alternative: watchdog-based live refresh — deferred, out of scope.

### Search-as-you-type
Search box filters via a `StringVar` trace; category checkboxes filter in combination. For ~5,000 records, filtering is < 1 ms, so no debouncing needed; if typing over many servers' combined indexes proves slow, debounce at 150 ms (open tuning knob, not a spec requirement).

### CSV export and clipboard
`csv` module writes the visible filtered rows (columns `name,category,x,y,z`) to a file picked with the Tkinter save dialog; clipboard copy uses `Tk.clipboard_clear`/`clipboard_append` writing `x,y,z` rounded to 2 decimals.

## Risks / Trade-offs

- [XML files with encoding quirks / `&` characters in prefab names] → parse with `ET` tolerant settings; per-file try/except records the failure and continues, per poi-indexing spec.
- [Very large save sets (many servers)] → lazy per-server parsing; only the selected server is indexed; cache avoids re-parsing.
- [Tkinter layout limits for very long result lists] → Treeview handles 5k rows fine; results are filtered before display.
- [`%APPDATA%` path differences / non-Windows dev] → default computed from `os.environ` at runtime, overridable via the root picker, tests point at the fixture.
