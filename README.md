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
## Status Projektu (69% - 9/13)

- [x] Rdzen okienkowy Qt6 / PySide6 pod CachyOS KDE (Wayland)
- [x] Bezstratny Mostek AI (bezposredni zapis mikro-modulow, zero wl-copy)
- [x] Wehikul Czasu (Time Machine) i cofanie zmian 1-kliknieciem
- [x] Importer skryptow .sh z pulpitu i Matryca Budowania (.zip / .lha)
- [x] Eksport 1-kliknieciem na pendrive USB THEA1200
- [x] Mostek FS-UAE + WinUAE Linux (odczyt CPU, JIT, RAM, Kickstart, FPS)
- [x] System Skorek (Aura3D, Vector Engine, Solaris, Gra 2)
- [x] Synchronizacja wspolnego rdzenia M68k i automatyczne README/CHANGELOG (PL/EN)
- [ ] Side-by-Side Import z modow (Oryginal PC .pof/.dds vs Amiga AGA .msh)
- [ ] Naprawa geometrii 1-kliknieciem (Auto-Stitch), edytor tekstur/palet AGA 256 kolorow i tryb wektorowy
- [ ] Kompletny pakiet audio statku (Paula 28 kHz: silniki, dzialka, eksplozje)
- [x] Tryb Streamera OBS (twitch.tv/maleczek69): pasek postepu, specyfikacja sprzetu, czat pomyslow widzow
- [ ] Wizualny Kreator Misji i Edytor Filmowy Scen Wektorowych z klockow (cutscenes_vec3d/)
<!-- AURA_STATUS_END -->

## Zrzut ekranu

![AuraStudio-IDE](docs/screenshots/ide_preview.png)
