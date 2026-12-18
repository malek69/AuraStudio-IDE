# Roadmapa Projektu: AuraStudio-IDE

## Faza 1: Fundament IDE i Bezstratny Mostek AI (v0.1 - v0.5)
- [x] Rdzen okienkowy Qt6 / PySide6 pod CachyOS KDE (Wayland)
- [x] Bezstratny Mostek AI (`WebChatBridge` + `AIBridge` z deduplikacja i ochrona sekretow)
- [x] Wehikul Czasu (`TimeMachinePatcher`) i cofanie zmian 1-kliknieciem
- [x] Pelna obsluga schowka `QWebEngineView` (`ClipboardReadWrite`) + auto-wysylanie wynikow
- [x] Przycisk `Wykonaj ODP AI` (automatyczny zbior i wykonanie wszystkich blokow z odpowiedzi)

## Faza 2: Telemetria Emulatorow i Profilowanie Projektow (v1.0 - v1.1)
- [x] Matryca Emulatorow: `Amiberry`, `AMULET 0.4.4`, `FS-UAE` (`68020/040/060`), `RetroArch PUAE`
- [x] Edytor motywow (`Theme`) i aktywnych zakladek per projekt w zakładce `Config`
- [x] Eksport 1-kliknieciem na pendrive USB THEA1200 i synchronizacja GitHub (`README`/`CHANGELOG`)

## Faza 3: Audyt Architektury THEA1200 i WHDLoad (v1.2)
- [x] Parser blokow Amiga HUNK (`.slave` bez `HUNK_RELOC32` i `movec` w `HUNK_CODE`) oraz limit 7.5 MB ExpMem
- [ ] Automatyczna walidacja glosnosci Pauli DMA (`#22-#28`) w kodzie `.s`
- [ ] Kontrola spojnosci `AGS/Amiga Game Selector.cfg` ze stanami `.uss`

## Faza 4: Tryb Streamera Twitch i Wizualny Rezyser Scen (v1.3+)
- [x] Tryb Streamera OBS (`twitch.tv/maleczek69`): pasek postepu, tryb anonimowy konsoli, nakladka HTML
- [ ] Rozbudowa `DemoDirectorWidget` o podglad osi czasu i eksport skryptow scen
