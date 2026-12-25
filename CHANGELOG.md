## v2.0.4 — 2026-12-26 (Synchronizacja ekosystemu THEA1200 Bare-Metal + Wiki)

* **Integracja `Astral Frontier v2.0.4` i `Aura3D v2.0.4`:** zaktualizowano `core/app.py`, `core/config.py`, `core/wiki_engine.py`, zweryfikowano obrazy RDB `.hdf` (`STATUS: OK - 100% ZGODNE Z THEA1200!`), profile `THEA1200` / `Turbo 68040 JIT` oraz `EngineSync`.
* **Dokumentacja & Wiki:** dodano linki do `docs/wiki/Home.md` w `README.md` i `README_EN.md` we wszystkich projektach ekosystemu.

# Changelog

## v0.7 (2026-12-23)
- Modulowy przycisk Hot-Reload (↻ Moduły) bez restartu IDE i przeladowywania czatu
- Optymalizacja RAM i DOM czatu (przycisk ⚡ usuwa stare wezly DOM i czysci cache HTTP)
- Inteligentne kopiowanie wyniku ostatniej komendy w konsoli oraz usuniecie Zastosuj z Czatu
- Oficjalne wytyczne WHDLoad (whdload.i v17, brak HUNK_BSS > 256KB przy relokacji w miejscu)

## [v1.2.0] - 2026-12-18

- Pelny audyt bezpieczenstwa AI Bridge i WebChatBridge (pojedynczy push, blokada .git)
- Audytor THEA1200 w EmuMatrix: skan rozpakowanego ExpMem 7.5 MB oraz binariow .slave (HUNK_RELOC32, movec)
- Poprawka Ctrl+C (SIGINT), limit bufora i maskowanie sciezek streamu w terminalu
- Atomowy zapis nakladki OBS oraz automatyczna synchronizacja README, ROADMAP i CHANGELOG (PL+EN)
