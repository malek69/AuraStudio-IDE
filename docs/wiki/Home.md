**Nawigacja:** [Strona Główna](Home.md) | [Moduły](Modules.md) | [Stałe & Rejestry](Constants.md) | [Struktura](Structure.md) | [Indeks API](API-Reference.md) | [Architektura](Architecture.md) | [Dystrybucja .HDF](Distribution-HDF.md)

---

# AuraStudio-IDE — Encyklopedia Techniczna

| Statystyka | Wartość |
|---|---|
| **Katalog projektu** | `/home/malek69/AuraStudio-IDE` |
| **Pliki projektu** | **62** |
| **Moduły kodu** | **36** |
| **Funkcje / Etykiety API** | **49** |
| **Stałe sprzętowe (`equ`)** | **0** |

## Spis rozdziałów Wiki
* **[Przegląd modułów kodu (`Modules.md`)](Modules.md)** — opis każdego pliku źródłowego i jego roli
* **[Stałe i adresy sprzętowe (`Constants.md`)](Constants.md)** — definicje `equ` i rejestrów
* **[Pełny Indeks API (`API-Reference.md`)](API-Reference.md)** — wszystkie 49 procedur z podglądem kodu
* **[Drzewo plików (`Structure.md`)](Structure.md)** — kompletna lista plików
* **[Architektura Silnika (`Architecture.md`)](Architecture.md)** — tryby THEA1200 Bare-Metal AGA i potok klatki
* **[Dystrybucja `.HDF` (`Distribution-HDF.md`)](Distribution-HDF.md)** — bootowalne obrazy FFS dla THEA1200 (PL/EN)

---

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
- [x] **Bezpieczne łatanie plików (`core/web_bridge.py` + `core/patcher.py`):** obsługa blokó
