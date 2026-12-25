## v2.0.4 — 2026-12-26 (THEA1200 Bare-Metal Ecosystem Sync & Wiki)

* **`Astral Frontier v2.0.4` & `Aura3D v2.0.4` Integration:** updated `core/app.py`, `core/config.py`, `core/wiki_engine.py`, verified RDB `.hdf` images (`STATUS: OK - 100% ZGODNE Z THEA1200!`), `THEA1200` / `Turbo 68040 JIT` profiles, and `EngineSync`.
* **Docs & Wiki:** added `docs/wiki/Home.md` links to `README.md` and `README_EN.md` across all ecosystem repositories.

# Changelog

## v0.7 (2026-12-23)
- Modular Hot-Reload button (↻ Moduły) without restarting IDE or reloading chat
- Chat RAM/DOM optimization (⚡ removes old DOM nodes and clears HTTP cache)
- Smart last-command output copy in terminal and removal of Apply from Chat
- Official WHDLoad v17 guidelines (no HUNK_BSS > 256KB for in-place relocation)

# Changelog (EN)

## [v1.2.0] - 2026-12-18

- Full security audit of AI Bridge & WebChatBridge (single git push, .git protection)
- THEA1200 auditor in EmuMatrix: unpacked 7.5 MB ExpMem check & .slave binary scan (HUNK_RELOC32, movec)
- Real SIGINT (Ctrl+C), buffer limit & stream path masking in terminal
- Atomic OBS overlay writer & automated README, ROADMAP and CHANGELOG (PL+EN) sync
