# Tasks

## 1. Z-axis flip (map_view)

- [x] 1.1 In `packages/poi-finder/src/poi_finder/map_view.py`, change `map_pixel` to `py = (size_z / 2 - z) / size_z * height` (X formula unchanged) and update `packages/poi-finder/tests/test_map_view.py`: center stays (640, 640), `(-5120, -5120)` maps to `(0.0, 1280.0)`, `(5120, 5120)` maps to `(1280.0, 0.0)`, `army_camp_07` (3177, 3648) maps to `px = (3177+5120)/10240*1280`, `py = (5120-3648)/10240*1280`; add a test asserting positive z lands above the center row; verify `pytest packages/poi-finder` passes.

## 2. In-game coordinates column (app)

- [x] 2.1 In `packages/poi-finder/src/poi_finder/app.py`, add a `coords` column to the results Treeview (after `z`) with a heading, and populate it per row with `E/W abs(x) - N/S abs(z)` (x ≥ 0 → E, x < 0 → W; z ≥ 0 → N, z < 0 → S; 0 → E/N); add tests in `packages/poi-finder/tests/test_app.py` verifying `E 300 - N 400`, `W 300 - S 400`, `E 0 - N 0` appear in the row values; verify `pytest packages/poi-finder` passes. CSV export columns stay unchanged.

## 3. Integration check

- [x] 3.1 Run the full test suite (`pytest`) and launch the GUI against the `example/SavesLocal` fixture; verify the results table shows the coordinates column and that checking `army_camp_07` (3177, 3648) draws its marker in the upper-right quadrant of the map.

## Workflow follow-up

- Archive the change after implementation is verified.
