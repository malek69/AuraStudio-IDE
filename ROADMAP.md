# Roadmapa Rozwoju: AuraStudio-IDE (v1.2+)

## Faza 1: Rdzeń IDE, Mostek AI i Wydajność UI (UKOŃCZONE)
- [x] **Dwupanelowy i trzypanelowy układ PySide6 (`core/app.py`):** wbudowana przeglądarka AI (`QWebEngineView`) + terminal `/bin/bash` + narzędzia.
- [x] **Bezlagowa komunikacja Czat <-> Konsola (`modules/web_pane.py`):** `MemoryHttpCache` + natychmiastowe wstrzykiwanie wyników z konsoli przez `execCommand(insertText)` bez blokowania schowka Wayland/X11.
- [x] **Modułowy Hot-Reload i optymalizacja czatu (`core/app.py` + `modules/web_pane.py`):** przeładowywanie modułów i odświeżanie projektu bez restartu IDE (`↻ Moduły`) oraz czyszczenie starych węzłów DOM i cache HTTP w przeglądarce (`⚡`).

## Faza 2: Audyt Architektury THEA1200 v1.0.5 i Testy Emulatorów (UKOŃCZONE)
- [x] **Parser bloków Amiga HUNK (`modules/emu_matrix.py`):** weryfikacja braku `HUNK_RELOC32` i uprzywilejowanego `movec` w `.slave` oraz limitu **`7.5 MB` (`$00780000`) ExpMem**.
- [x] **Rozdzielenie formatów paczek:** automatyczna kontrola braku `S/startup-sequence` w `.lha` (WHDBoot / Amiberry) oraz automatyczne generowanie `S/startup-sequence` w `_THEA1200.zip` (FS-UAE / dyski AmigaOS).
- [x] **Presety emulatorów:** gotowe szablony dla `THEA1200 Stock v1.0.5 (Amiberry WHDBoot)`, `A1200 Turbo 68030 JIT (FS-UAE)`, `A1200 Baremetal 68020` oraz `A1200 Extreme 68060 JIT`.

## Faza 3: Narzędzia Deweloperskie Amiga AGA & Audio (W TRAKCIE)
- [ ] **Automatyczna walidacja głośności Pauli DMA (`#22-#28`)** w plikach `.s` / `.i` podczas audytu projektu.
- [ ] **Kontrola spójności `AGS/Amiga Game Selector.cfg`** ze stanami `.uss` (ochrona `z3mem_size`, `fastmem_size` i `cpu_model`).

## Faza 4: Tryb Streamera Twitch i Wizualny Reżyser Scen (v1.3+)
- [x] **Tryb Streamera OBS (`twitch.tv/maleczek69`):** pasek postępu kamieni milowych, tryb anonimowy konsoli i nakładka HTML (`~/.aurastudio/obs_overlay.html`).
- [ ] **Wizualny warsztat statków 3D i podgląd osi czasu scen** (`DemoDirectorWidget`).
