# pkHG-Re — First Flight R10

Source snapshot based on BluRosie/hg-engine upstream commit 7ddbf007e2aac272b1e7abbd54c023acc4affe6f. Keep the upstream main branch separate from this ROMhack.

R10 includes the First Flight rework, updated encounters, trainers, QoL, field moves, and the new Tide Cave and Violet City clearing. The build pipeline regenerates edited native map assets from the supplied base ROM, not from checked-in ROM extracts. Class 138 reuses the five identical existing upstream class 034 blobs; no new binary asset blobs are introduced.

## Build

Follow the upstream build documentation and use your own supported US HeartGold ROM as rom.nds. In a clean checkout, provide PDSMS-MCP version 0.2.0 (Smart Drawing, branch feat/p02-smart-grass, commit 72bde35d) installed in a Python virtual environment. Pass the matching interpreter as PDSMS_MCP_PYTHON=/absolute/path/to/venv/bin/python if it differs from the Makefile default. Use the normal hg-engine toolchain and make workflow; the R10 finalizer validates the local source-built pre-Tide image before replacing the output. Do not use old generated base directories when rebuilding.

The released R10 ROM CRC is 6D7358C6; SHA-256 is 46b6362379400b16ea704762aaf865017579966e149c882c93cdbd71b9c9af11 for the tested toolchain. Compiler differences may affect byte equality.

No ROM, saves, extracted map model files, personal links, screenshots or private replay logs are distributed in this publication. The release source snapshot preserves the actual game code, data definitions, generation scripts, and regression test programs. The original local release commit and private source backup remain unchanged. Native saves, not savestates, should be used across game builds.

The separately documented playtest harness is on feat/pkhg-playtest-tools. The PDSMS-MCP repository is maintained separately.
