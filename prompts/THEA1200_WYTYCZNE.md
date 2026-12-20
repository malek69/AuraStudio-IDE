# THEA1200 (Firmware v1.0.5 / Amiberry Lite 5.8.10) — Wytyczne Produkcyjne IDE

Obowiązujące zasady przy tworzeniu, konwersji i testowaniu produkcji `.lha` dla konsoli **THEA1200** w **AuraStudio-IDE**.

## 1. Limity sprzętowe THEA1200 v1.0.5
* **Procesor i chipset:** emulowany MC68020/68040 + FPU, pełny chipset **AGA**.
* **Pamięć RAM:** **2 MB Chip RAM** oraz maksymalnie **7.5 MB ExpMem** (`$00780000`). Próba alokacji `8 MB` (`$00800000`) lub więcej powoduje błąd pamięci przy starcie WHDLoad.
* **Nośnik USB:** tablica partycji **MBR** (`dos`), system plików **FAT32** lub **exFAT**, maks. **255 plików** w jednym folderze.
* **Kickstart ROM:** konsola THEA1200 automatycznie kopiuje wbudowane obrazy ROM z pamięci wewnętrznej do `THEA1200/whdboot/save-data/Kickstarts/` przy pierwszym uruchomieniu gry/dema na bazie plików `.RTB`.

## 2. Struktura USB i baza `whdload_db.xml`
* **Katalogi na USB:** w firmware **v1.0.5** pliki `.lha` można umieszczać w dowolnym folderze (np. `Demos/`, `Games/`), nie ma wymogu trzymania ich wyłącznie w `Games/`.
* **Wpis w `THEA1200/whdboot/game-data/whdload_db.xml`:** wymagany dla produkcji AGA potrzebujących konkretnego zegara CPU/JIT lub chipsetu AGA. Wpis `<game filename="..." sha1="...">` musi zawierać dokładną sumę **SHA-1** pliku `.lha`, dokładny podkatalog `<subpath>` i nazwę pliku `<slave_default>`:
  * Dema/gry `640×480` oraz silniki 3D: `CHIPSET=AGA`, `CPU=68040`, `JIT=TRUE`, `FAST_RAM=8`.
  * Klasyczne dema/gry `320×256` wrażliwe na taktowanie (np. *Fluke*, *Fluke 2*): `CHIPSET=AGA`, `CPU=68020`, `JIT=FALSE`, `FAST_RAM=8`.
* **Aktualizacje WHDBoot:** zachować oryginalne `boot-data.zip` oraz `AmiQuit` z pakietu Retro Games Ltd. (odpowiadają za powrót do menu konsoli); aktualizować wyłącznie sam plik `whdload_db.xml`.

## 3. Tryby graficzne AGA na THEA1200
* **`640×480` Non-Interlaced AGA (bez przeplotu):** pod WHDLoad (bez `intuition.library`) stosować `BPLCON0 = $8210`, `DIWSTOP = $1cc1`, `BPL1MOD = $0050`, `BPL2MOD = $0050` (dokładnie `240 × 160 B = 38 400 B` na bitplan).
* **Ochrona przed natychmiastowym wyjściem:** blokować odczyt `CIAAPRA` (Fire / LMB) przez pierwsze **50 klatek (1 s)** po starcie z karuzeli.
* **Amiga Game Selector (AGS):** nie zmieniać rozmiarów pamięci ani modelu CPU w `AGS/Amiga Game Selector.cfg` (powiązane z `.uss`); bezpieczne przyspieszenie to `cpu_throttle=0.0`, `amiberry.cpu_idle=0`, `amiberry.save_state_on_exit=false`. Folder `AGS/SHARED/` montuje się jako **`DH9:SHARED`**.
---

## 6. Wewnętrzna architektura THEA1200 (warstwa Manhattan, Workbench `.vhd`/`.uae`, `CD0:` i peryferia)
* **Warstwa Manhattan (Retro Games Ltd.):** nadzoruje okrojony emulator Amiberry i przy każdym uruchomieniu twardo wymusza wbudowany **Kickstart 3.1 (rev 40.68)** — nadpisanie ROM-ów w pliku `.uae` lub `Kickstarts/` jest automatycznie cofane przez Manhattan, dlatego wszystkie produkcje i pliki `.slave` muszą być w 100% kompatybilne z Kickstartem 3.1.
* **Tryb Workbench (`.vhd` + `.uae` na USB):** po włożeniu pustego pendrive'a FAT32/exFAT i uruchomieniu trybu Workbench konsola kopiuje na USB dwa obrazy dysków **`.vhd`** oraz plik konfiguracyjny **`.uae`** (gdzie fabrycznie skonfigurowane jest **8 MB Fast RAM** — stąd limit `<= 7.5 MB` dla `ws_ExpMem` w WHDLoad, ponieważ `0.5 MB` zajmuje sam WHDLoad).
* **Obrazy CD-ROM (`CD0:`) i dyskietek (`.adf`):** zewnętrzne napędy CD-ROM USB oraz stacje dyskietek USB nie są obsługiwane (z wyjątkiem *Greaseweazle* przy zegarze `14 MHz`), ale **obrazy płyt CD (`.iso`/`.cue`)** można montować w `CD0:` (po skopiowaniu sterownika `CD0` z `Storage/DOSDrivers` do `Devs/DOSDrivers`), a obrazy **`.adf`** montować przez *System Manager* (uruchamiane resetem `Ctrl + Amiga + Amiga`).
* **Peryferia i sieć:** oryginalna mysz Amigi 9-pin przez adapter USB działa w Workbenchu poprawnie; joysticki 9-pin przez adapter USB wymagają mapowania przycisku Fire; połączenie sieciowe jest możliwe przez port szeregowy USB-Serial (*Roadshow* / *Miami* na `serial.device`) — zarówno z komputerem PC, jak i autonomicznie przez wirtualny modem Wi-Fi SLIP/PPP na mikrokontrolerze **ESP32 / ESP8266** (np. projekt `thea1200_esp_wifi`).


## 5. Dodatkowe reguły techniczne `.slave` (WHDLoad v17) i zarządzanie plikami roboczymi
* **Dokładny układ nagłówka `WHDLOADS` v17 (`54 B` / `$36`):**
  * `+$00`: `moveq #-1,d0; rts` (`4 B`, `ws_Security = $70ff4e75`)
  * `+$04`: `"WHDLOADS"` (`8 B`), `+$0c`: `ws_Version = 17` (`2 B`), `+$0e`: `ws_Flags = $0026` lub `$0036` (`2 B`)
  * `+$10`: `ws_BaseMemSize = $00200000` (`4 B`), `+$20`: `ws_ExpMem = $00780000` (`4 B`, maks. `7.5 MB` na THEA1200)
  * `+$32`: `ws_config = 0` (`2 B` — **obowiązkowe** dla `ws_Version >= 17`; brak tych 2 bajtów powoduje błąd `Slave is illegal.`).
* **Wyjście do menu WHDLoad (`resload_Abort`):** wywoływać wyłącznie przez **`jmp 4(a2)`** (nigdy `jsr 4(a2)`) z kodem przyczyny na stosie (`pea TDREASON_OK.w` / `pea -1.w` z `a0 = resload`).
* **Rozmieszczenie hunków AGA w pamięci:** wszystkie sekcje zawierające listy Coppera (`cop_chip`), bufory bitplanów (`bpl_chip`) oraz próbki audio Paula (`mod_chip`) muszą trafić do **Chip RAM (`$00040000–$1FFFFF`)**; w `ExpMem` (Fast RAM) mogą znajdować się wyłącznie sekcje `CODE`, tablice obliczeniowe, bufor `chunky` oraz `Z-Buffer`.
* **Izolacja plików roboczych:** wszystkie tymczasowe kompilacje `.slave` i paczki testowe `.lha` należy trzymać w katalogu `build/test_lha/` i nigdy nie nadpisywać plików w `releases/` ani `releases/FROZEN/`.

## 7. Diagnostyka Amiberry WHDBoot (`--log` + telemetry)
- Przy uruchamianiu testów `.lha` przez Amiberry zawsze przekazywać `-s chipset=aga -s chipmem_size=4 -s z3mem_size=16 -s fpu_model=68881 --log` oraz filtrować wyjście po `RES ->|PAL mode|AUD0|WHD|Abort|Exception|Kickstart|Boot|PC=`.
- Kompilacja `.slave` w `vasmm68k_mot` **wymaga** wcięcia dyrektyw/instrukcji oraz flag `-m68020 -Fhunkexe -kick1hunks -no-opt -nosym`.
