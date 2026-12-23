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
