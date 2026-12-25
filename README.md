> **Dokumentacja techniczna Wiki:** [docs/wiki/Home.md](docs/wiki/Home.md) | [Architektura](docs/wiki/Architecture.md) | [Moduły](docs/wiki/Modules.md) | [API Reference](docs/wiki/API-Reference.md)

**Polski** | [English](README_EN.md)

# AuraStudio-IDE

Uniwersalne, modułowe środowisko twórcze (Low-Code / Visual Blocks) pod **CachyOS KDE (Wayland)** dla silników **Aura3D**, **Vector Engine**, gier na **THEA1200 / Amiga AGA** oraz transmisji na żywo (**Twitch**).

## Główne moduły
- **Bezstratny Mostek AI (Zero `wl-copy`):** Wbudowany czat z bezpośrednim zapisem mikro-modułów na dysk i automatycznymi kopiami zapasowymi (Time Machine).
- **Matryca Budowania i Wydań:** Kompilacja wielu wariantów sprzętowych naraz, generowanie paczek `.zip`/`.lha` oraz eksport 1-kliknięciem na pendrive USB **THEA1200**.
- **Telemetria Emulatorów (FS-UAE / WinUAE Linux):** Podgląd specyfikacji sprzętu (CPU, JIT, RAM, Kickstart), wskaźniki FPS/pamięci na żywo i przechwytywanie błędów.
- **Universal 3D & Texture Studio:** Wizualny warsztat statków, obiektów wektorowych/teksturowanych, palet AGA 256 kolorów i audio Paula 28 kHz (Side-by-Side import z modów).
- **GitHub Docs & Release:** Automatyczna aktualizacja `README`, `CHANGELOG` i `ROADMAP` (PL/EN) we wszystkich połączonych projektach.

<!-- AURA_STATUS_START -->
## Status Projektu (70% - 7/10)

- [x] **Dwupanelowy i trzypanelowy układ PySide6 (`core/app.py`):** wbudowana przeglądarka AI (`QWebEngineView`) + terminal `/bin/bash` + narzędzia.
- [x] **Bezlagowa komunikacja Czat <-> Konsola (`modules/web_pane.py`):** `MemoryHttpCache` + natychmiastowe wstrzykiwanie wyników z konsoli przez `execCommand(insertText)` bez blokowania schowka Wayland/X11.
- [x] **Bezpieczne łatanie plików (`core/web_bridge.py` + `core/patcher.py`):** obsługa bloków `<<<AURA_FILE>>>` z automatycznym backupem oraz jednoliniowym `save` Base64.
- [x] **Parser bloków Amiga HUNK (`modules/emu_matrix.py`):** weryfikacja braku `HUNK_RELOC32` i uprzywilejowanego `movec` w `.slave` oraz limitu **`7.5 MB` (`$00780000`) ExpMem**.
- [x] **Rozdzielenie formatów paczek:** automatyczna kontrola braku `S/startup-sequence` w `.lha` (WHDBoot / Amiberry) oraz automatyczne generowanie `S/startup-sequence` w `_THEA1200.zip` (FS-UAE / dyski AmigaOS).
- [x] **Presety emulatorów:** gotowe szablony dla `THEA1200 Stock v1.0.5 (Amiberry WHDBoot)`, `A1200 Turbo 68030 JIT (FS-UAE)`, `A1200 Baremetal 68020` oraz `A1200 Extreme 68060 JIT`.
- [ ] **Automatyczna walidacja głośności Pauli DMA (`#22-#28`)** w plikach `.s` / `.i` podczas audytu projektu.
- [ ] **Kontrola spójności `AGS/Amiga Game Selector.cfg`** ze stanami `.uss` (ochrona `z3mem_size`, `fastmem_size` i `cpu_model`).
- [x] **Tryb Streamera OBS (`twitch.tv/maleczek69`):** pasek postępu kamieni milowych, tryb anonimowy konsoli i nakładka HTML (`~/.aurastudio/obs_overlay.html`).
- [ ] **Wizualny warsztat statków 3D i podgląd osi czasu scen** (`DemoDirectorWidget`).
<!-- AURA_STATUS_END -->

## Wytyczne THEA1200 v1.0.5 & Emulatory

  * [Wytyczne THEA1200 (Firmware v1.0.5 / Amiberry Lite 5.8.10)](docs/THEA1200_WYTYCZNE.md)
  * [Wytyczne WHDLoad (.SLAVE/.LHA) oraz wszystkich emulatorów (Amiberry, FS-UAE, WinUAE, RetroArch PUAE)](docs/WHDLOAD_I_EMULATORY_WYTYCZNE.md)

## Zrzut ekranu

![AuraStudio-IDE](docs/screenshots/ide_preview.png)

- **Amiga & THEA1200 Guru Book (Złote Zasady AmigaOS HUNK, WHDLoad & THEA1200):** [docs/AMIGA_THEA1200_GURU_BOOK.md](docs/AMIGA_THEA1200_GURU_BOOK.md)
