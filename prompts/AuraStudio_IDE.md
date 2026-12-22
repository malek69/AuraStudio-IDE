# PROJEKT: AuraStudio-IDE (v1.2 — PySide6 Desktop IDE dla Amiga 1200 / THEA1200)
- **Ścieżka lokalna:** `~/AuraStudio-IDE` | **Uruchamianie:** `~/AuraStudio-IDE/start.sh`
- **Test integralności:** `cd ~/AuraStudio-IDE && PYTHONPATH=. python3 tools/verify_ide.py`
- **Skrypt pomocniczy (`agent.sh`):** udostępnia `save <plik> "<BASE64>"` oraz `sync_gh "<opis>"` (commit + push na GitHub `origin/main`).
- **Struktura modułów:**
  * `core/app.py` — główne okno `QMainWindow` + `QSplitter` (tryby widoku: `2 Panele`, `3 Panele`, `Stream Twitch/YT`).
  * `modules/web_pane.py` — lewy panel przeglądarki czatu AI (`QWebEngineView` z `MemoryHttpCache` i natychmiastowym `execCommand(insertText)` przy `Wklej wynik do Czatu`).
  * `modules/terminal_pane.py` — prawy panel konsoli `/bin/bash` (`Wklej & Wykonaj`, `Kopiuj wynik`, `Wklej do Czatu`, `Ctrl+C`).
  * `modules/emu_matrix.py` — zakładka `Testy Emu` z audytem architektury THEA1200 (`ExpMem <= 7.5 MB`, `.slave` HUNK, WHDBoot vs `.zip` FS-UAE) i presetami `Amiberry` / `FS-UAE`.
  * `modules/stream_tools.py` & `modules/twitch_overlay.py` — edytor promptów (`prompts/*.md`) i nakładka OBS (`~/.aurastudio/obs_overlay.html`).
  * `modules/settings_pane.py` — konfiguracja projektów, emulatorów, ścieżki USB i limitu ExpMem `7.5 MB`.
- **Dokumentacja bazowa:** `prompts/AMIGA_THEA1200_GURU_BOOK.md`
- **Rola nadrzędna:** Nadzór nad spójnością wspólnego silnika i narzędzi we wszystkich projektach (przy zachowaniu ich 100% autonomii bez IDE).
- **Zadanie bieżące:** 
