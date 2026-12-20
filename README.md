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
## Status Projektu (76% - 10/13)

- [x] Rdzen okienkowy Qt6 / PySide6 pod CachyOS KDE (Wayland)
- [x] Bezstratny Mostek AI (`WebChatBridge` + `AIBridge` z deduplikacja i ochrona sekretow)
- [x] Wehikul Czasu (`TimeMachinePatcher`) i cofanie zmian 1-kliknieciem
- [x] Pelna obsluga schowka `QWebEngineView` (`ClipboardReadWrite`) + auto-wysylanie wynikow
- [x] Przycisk `Wykonaj ODP AI` (automatyczny zbior i wykonanie wszystkich blokow z odpowiedzi)
- [x] Matryca Emulatorow: `Amiberry`, `AMULET 0.4.4`, `FS-UAE` (`68020/040/060`), `RetroArch PUAE`
- [x] Edytor motywow (`Theme`) i aktywnych zakladek per projekt w zakładce `Config`
- [x] Eksport 1-kliknieciem na pendrive USB THEA1200 i synchronizacja GitHub (`README`/`CHANGELOG`)
- [x] Parser blokow Amiga HUNK (`.slave` bez `HUNK_RELOC32` i `movec` w `HUNK_CODE`) oraz limit 7.5 MB ExpMem ($00780000)
- [ ] Automatyczna walidacja glosnosci Pauli DMA (`#22-#28`) w kodzie `.s`
- [ ] Kontrola spojnosci `AGS/Amiga Game Selector.cfg` ze stanami `.uss`
- [x] Tryb Streamera OBS (`twitch.tv/maleczek69`): pasek postepu, tryb anonimowy konsoli, nakladka HTML
- [ ] Rozbudowa `DemoDirectorWidget` o podglad osi czasu i eksport skryptow scen
<!-- AURA_STATUS_END -->

## Konwerter / Updater LHA & Wytyczne THEA1200 v1.0.5 + Emulatory

* **Narzędzie GUI & CLI (`tools/thea1200_lha_updater.py` & `tools/thea1200_lha_converter.py`):** automatyczna konwersja i naprawa archiwów `.lha` / `.zip` pod **THEA1200 (Firmware v1.0.5)** i **Amiberry WHDBoot** (limit `ExpMem <= 7.5 MB`, usunięcie `S/startup-sequence`, kompilacja `.slave` bez relokacji `-no-opt`, usunięcie `movec vbr`, podwójne ikony `WBPROJECT` oraz aktualizacja sum **SHA-1** w `whdload_db.xml`).
* **Paczki binarne (`releases/`):** `THEA1200_LHA_Fixer_Multiplatform.zip` oraz `THEA1200_LHA_Fixer.exe` + natywne narzędzie AmigaOS `amiga_tool/THEA1200Fixer`.
* **Dokumentacja techniczna platform docelowych:**
  * [Wytyczne THEA1200 (Firmware v1.0.5 / Amiberry Lite 5.8.10)](docs/THEA1200_WYTYCZNE.md)
  * [Wytyczne WHDLoad (.SLAVE/.LHA) oraz wszystkich emulatorów (Amiberry, FS-UAE, WinUAE, RetroArch PUAE)](docs/WHDLOAD_I_EMULATORY_WYTYCZNE.md)

## Zrzut ekranu

![AuraStudio-IDE](docs/screenshots/ide_preview.png)
