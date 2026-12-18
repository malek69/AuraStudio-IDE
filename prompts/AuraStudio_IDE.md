# PROJEKT: AuraStudio-IDE (v1.1 — PySide6 Desktop IDE dla Amiga 1200 / THEA1200)
- **Ścieżka lokalna:** `~/AuraStudio-IDE` | **Uruchamianie:** `cd ~/AuraStudio-IDE && PYTHONPATH=. python3 core/app.py`
- **Test integralności:** `cd ~/AuraStudio-IDE && PYTHONPATH=. python3 tools/verify_ide.py`
- **Skrypt pomocniczy (`agent.sh`):** udostępnia `save <plik> "<BASE64>"` (dekoduje i sprawdza składnię Pythona) oraz `sync_gh "<opis>"` (commit + push na GitHub `origin/main`).
- **Struktura modułów:**
  * `core/app.py` — główne okno `QMainWindow` + `QSplitter` (tryby widoku: `2 Panele`, `3 Panele`, `Stream Twitch/YT` z zapamiętywaniem szerokości myszką).
  * `core/config.py` — konfiguracja `StudioConfig` (`~/.aurastudio/config.json` + profile projektów z `profiles/*.json`).
  * `core/web_bridge.py` & `core/ai_bridge.py` — przycisk `Zastosuj z Czatu` (parsuje bloki `<<<AURA_FILE path="...">>> ... <<<END_FILE>>>` z kopią zapasową w `core/patcher.py`).
  * `modules/web_pane.py` — lewy panel przeglądarki czatu AI (`QWebEngineView` z dostępem do schowka i zoomem 2K).
  * `modules/terminal_pane.py` — prawy panel wbudowanej konsoli `/bin/bash` (`Wklej & Wykonaj`, `Kopiuj wynik`, `Wklej do Czatu`, `Ctrl+C`).
  * `modules/emu_matrix.py` — zakładka `Testy Emu` z audytem architektury Amigi/THEA1200 i uruchamianiem paczek na `Amiberry`, `FS-UAE` (`68020/040/060`) oraz `RetroArch PUAE`.
  * `modules/stream_tools.py` & `modules/twitch_overlay.py` — zakładka `Prompty` (edytor `prompts/00_GLOWNE_WYTYCZNE.md` + prompty projektowe) oraz lista kamieni milowych dla nakładki OBS (`~/.aurastudio/obs_overlay.html`).
  * `modules/settings_pane.py` — zakładka `Config` (ścieżka USB, limit ExpMem THEA1200, tryb widoku).
  * `modules/demo_director_ui.py`, `modules/drift_ui.py`, `modules/audio_player.py`, `modules/github_docs.py` — reżyser scen, synchronizacja zmian z silnikiem `Aura3D`, odsłuch audio i generator `CHANGELOG`.
- **Zadanie bieżące:** Zrób pełny audyt kodu `AuraStudio-IDE` i zaproponuj ulepszenia.
