# POI Finder

A Tkinter GUI to look up points of interest (POIs) on 7 Days to Die server saves:
prefab POIs (`prefabs.xml`), city zones (`zones.json`), and spawn points
(`spawnpoints.xml`), searchable by name, filterable by category, with coordinate
copy (`x,y,z`, paste-ready for the teleport console command) and CSV export.
Save data is read-only.

## Workspace layout

uv workspace with two packages:

- `packages/poi-core` — library: server discovery (`hosts.txt`,
  `RemoteWorldInfo.xml` labels), parsing, per-server cache with file
  fingerprints, `PoiRecord` model, and incremental `.blocks.nim` block cache.
- `packages/poi-finder` — the Tkinter GUI app, depends on `poi-core`.

```
pyproject.toml          # workspace root: dev group (pytest, black), config
packages/poi-core/      # library + its tests (including shared test fixtures)
packages/poi-finder/    # GUI app + its tests
packages/conftest.py    # shared fixture paths for the test suite
```

## Install

From the workspace root:

```
uv sync --all-packages
```

(`uv sync` alone does not install workspace members in a virtual-root
workspace, so use `--all-packages`.)

## Run

```
uv run poi-finder                                       # default saves root (see Linux/Windows defaults below)
uv run poi-finder --root <saves folder>                 # browse a custom saves root
uv run poi-finder --root <saves folder> --list          # print discovered servers and exit
uv run poi-finder --localization <Localization.csv>     # override the default game data path
```

### Default paths

On Windows, saves come from `%APPDATA%\7DaysToDie\SavesLocal` and game data
(`Localization.csv`, `Data/Prefabs`, `Data/Config/blockplaceholders.xml`, POI
previews) from `%ProgramFiles(x86)%\Steam\steamapps\common\7 Days To Die`.

On Linux, the first existing folder in each ordered list is used:

- Saves: `~/snap/steam/common/.local/share/7DaysToDie/SavesLocal`,
  `$XDG_DATA_HOME/7DaysToDie/SavesLocal` (or `~/.local/share/7DaysToDie/SavesLocal`),
  `~/.var/app/com.valvesoftware.Steam/data/7DaysToDie/SavesLocal`
  (falls back to the snap path when none exist).
- Game data: `~/snap/steam/common/.local/share/Steam/steamapps/common/7 Days To Die`,
  `$XDG_DATA_HOME/Steam/steamapps/common/7 Days To Die` (or
  `~/.local/share/Steam/steamapps/common/7 Days To Die`),
  `~/.steam/steam/steamapps/common/7 Days To Die`,
  `~/.var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/common/7 Days To Die`.

`--root` and `--localization` always take precedence over these defaults.

In the app: pick a server, type a name search (case-insensitive substring),
toggle category checkboxes (prefab/city/spawn), and use the **Block** dropdown
next to them to restrict prefab results to POIs containing one of six exact
vending machine blocks (`cntVendingMachine`, `cntVendingMachineTrader`,
`cntVendingMachine2`, `cntVendingMachineEnergy`, `cntVendingMachineWater`,
`cntVendingMachineSnacksFull`); options show the `Localization.csv` display name
plus the internal name. The block index is built from the game's `Data/Prefabs`
`.blocks.nim` files and `Data/Config/blockplaceholders.xml` (assuming
`VendingEnabled=true`, ignoring `!VendingEnabled` options, and computing each
working machine's chance as its `prob` divided by the total enabled `prob`
inside its placeholder), and cached incrementally in
`%APPDATA%\POIFinder\block_cache.json` (with a `.meta.json` fingerprint
sidecar), so saves are never modified. When a vending-machine block filter is
active, the **Chance** column shows the selected machine's spawn percentage
(`100%` for direct or trader-enabled matches); it is blank when no filter is
selected. Check **100% only** next to the Block dropdown to show only prefab
POIs with a 100% chance for the selected machine (it has no effect when no
vending-machine filter is selected). Right-click a result row or press `Ctrl+C` to copy its `x,y,z`
coordinate, and use **Export CSV** to save the filtered rows
(`name,category,x,y,z`, without the Chance column).

Selecting a result row highlights its marker on the map with a thicker yellow
outline (and a slightly larger dot, or highlighted corner box for city zones),
even when its checkbox is unchecked; checked rows keep their normal black
outline. Below the map legend, the selected prefab's `.jpg` preview from the
game's `Data/Prefabs/POIs` folder (matched case-insensitively via the same game
root as the block index) is shown fitted into a 256×256 box while preserving its
aspect ratio; city/spawn rows, missing game data, or unreadable images show
`no preview`. Previews are decoded with Pillow and game files are only read.

## Test and format

```
uv run pytest            # tests run against self-contained fixtures in packages/poi-core/tests/fixtures
uv run black --check .   # formatting check
uv run black .           # format
```

The test fixtures under `packages/poi-core/tests/fixtures/` include a small
extract of `Localization.csv` and the minimal save files needed by the unit
tests (`hosts.txt`, `RemoteWorldInfo.xml`, `prefabs.xml`, `zones.json`,
`spawnpoints.xml`, `map_info.xml`, `biomes.png`); no separate example save is
required.

## License

MIT — see [LICENSE](LICENSE).
