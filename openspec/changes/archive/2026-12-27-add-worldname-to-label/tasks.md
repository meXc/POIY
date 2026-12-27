# Tasks

## 1. Label implementation (poi-core)

- [x] 1.1 In `packages/poi-core/src/poi_core/discovery.py`, read `worldName` and `gameName` from `RemoteWorldInfo.xml` and compose the world label as `worldName (gameName)` (worldName only → `worldName`, gameName only → `gameName`, neither → folder name), keeping `display_label` as `<world label> @ <address>` and the existing "unknown address" fallback; update `test_full_label_from_hosts_and_remote_world_info` in `packages/poi-core/tests/test_discovery.py` to expect `spielundspass (2026_06_29) @ 157.90.181.56:26928` and verify `pytest packages/poi-core` passes.
- [x] 1.2 Add tests in `test_discovery.py` for the new fallbacks — worldName-only label, gameName-only label (no empty parentheses), missing/malformed `RemoteWorldInfo.xml` → folder name — and verify `pytest packages/poi-core` passes.

## 2. Integration check

- [x] 2.1 Run the full test suite (`pytest`) and launch the GUI against the `example/SavesLocal` fixture; verify the server row shows `spielundspass (2026_06_29) @ 157.90.181.56:26928` with no GUI code changes required.

## Workflow follow-up

- Archive the change after implementation is verified.
