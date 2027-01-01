# pkHG-Re headless playtest harness

Source-only snapshot of the tooling used to test pkHG-Re First Flight through R10. This is a companion to hg-engine, not a fork of DeSmuME or a general-purpose MCP server. The original [py-desmume](https://github.com/SkyTemple/py-desmume/) package is used unchanged. Tested in Ubuntu under WSL2 with Python 3.12.

## Install

From the repository root:
```sh
python3 -m venv .venv-playtest
source .venv-playtest/bin/activate
pip install -r scripts/pkhg_re/requirements-playtest.txt
```

Use your own lawfully obtained ROM, compiled game, and a copy of a native battery save. No ROM, game assets, native saves, savestates, screenshots or private playtest traces are included. Use a dedicated disposable QA directory and a copy of the built ROM, not a player save. Keep HOME and XDG_CONFIG_HOME/DATA_HOME/CACHE_HOME isolated when running the emulator. Linux SDL dummy enables headless execution.

## Tools

- `playtest_step.py`: controller-only step from a hash-checked fixture. Outputs a screenshot, state and manifest.
- `playtest_session.py`: persistent JSON-lines controller with frame stepping, touch, keys, optional read-only telemetry and field walking; supports replay and explicit battery-save export.
- `load_battery_save.py`: copies a 512 KiB HGSS raw native save into an isolated configuration, loads normally and outputs a hash-checked replay fixture.
- `plan_field_path.py`: A* route suggestion from map matrix and tile permissions. Dynamic obstacles, ledges, slopes and scripts still require actual gameplay.
- `read_party_telemetry.py`: checks party records and checksums; reads species, HP, levels, XP, EVs, moves, badges and money.
- `read_battle_ai.py`: checks actual battle trainer IDs and AI header flags from a validated snapshot.
- `test_desmume_smoke.py`: boot, repeatable state replay and a write-and-restore check of hg-engine's dedicated test communication address. Unlike normal playtest commands, this smoke test temporarily writes to emulated scratch memory.
- `test_fresh_boot.py`: genuinely fresh boy and girl intro, bedroom idle and real input regression.
- `test_fresh_starter.py`: pkHG-Re-specific Mom/Treecko sequence, native save export and independent cold reload.

## Typical workflow

Set FIELD_SYMBOL to the gFieldSysPtr address in the **matching build's** offsets.ini/linker map. Telemetry layouts and test paths are HGSS/hg-engine-specific and may need adapting for other builds; no automatic assumption of compatibility. Run from the root:
```sh
export FIELD_SYMBOL=0x023de010 # example used for R10; check your build
python scripts/pkhg_re/load_battery_save.py build.nds copy.sav qa-boot --field-symbol "$FIELD_SYMBOL"
# Reuse the isolated config created by the loader.
export HOME="$PWD/qa-boot/home" XDG_CONFIG_HOME="$PWD/qa-boot/config"
export XDG_DATA_HOME="$PWD/qa-boot/data" XDG_CACHE_HOME="$PWD/qa-boot/cache"
python scripts/pkhg_re/playtest_session.py build.nds qa-boot/step.dst qa-session --field-symbol "$FIELD_SYMBOL" --frameskip 5
```

Enter one JSON object per line:
```json
{"id":"Look","actions":["120"]}
{"id":"Move","actions":["UP:1:16:30"]}
{"id":"Interact","actions":["A:1:4:120"]}
{"export":"Checkpoint"}
```
Enter `quit` to end the session. Inputs are frames, KEY:repeat:hold:delay, or touch:x:y:delay. Screenshots show both screens. A completed step is evidence, not by itself proof of correct gameplay; inspect the screenshot and telemetry. Savestates are bound to the SHA-256 of their ROM and must not be migrated across builds; migrate native saves instead.

Fresh-start test (run with a new output directory):
```sh
python scripts/pkhg_re/test_fresh_boot.py build.nds --output qa-fresh --field-symbol "$FIELD_SYMBOL"
python scripts/pkhg_re/test_fresh_starter.py build.nds --output qa-starter --field-symbol "$FIELD_SYMBOL"
```
The second test assumes the pkHG-Re opening and Treecko starter. No general battle AI or automatic playthrough is implied: the orchestrating agent decides inputs and assesses results. For map editing, use [PDSMS-MCP](https://github.com/SilverDeyZ/PDSMS-MCP/tree/feat/p03-native-terrain); DSPRE-MCP v0.1.0 was used unchanged for inspection. The build and release workflow remains separate.
