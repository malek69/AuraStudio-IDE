# WHDLoad (.SLAVE / .LHA) oraz Wszystkie Emulatory Amigi — Wytyczne IDE

Wspólne standardy budowania, pakowania i uruchamiania produkcji Amiga 1200 AGA w **WHDLoad**, **Amiberry**, **FS-UAE** oraz **WinUAE**.

---

## 1. Standard WHDLoad (`.slave` oraz archiwa `.lha`)
* **Kompilacja `.slave` w `vasmm68k_mot`:**
  `vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -no-opt -nosym slave.s -o Nazwa.slave`
  Flaga **`-no-opt`** jest obowiązkowa — brak tej flagi generuje sekcję relokacji `HUNK_RELOC32` (`$03EC`), przez co WHDLoad odrzuca plik komunikatem `Slave is illegal, contains relocations`.
* **Nagłówek `WHDLOADS` (v17):**
  * `ws_Version = 17`, `ws_Flags = $0026` lub `$0036`, `ws_ExpMem <= $00780000` (`7.5 MB`).
  * **Zakaz `movec` w User Mode:** instrukcje `movec vbr,d0` lub `movec cacr,d0` rzucają wyjątek `Illegal Instruction ($10)` na MC68040. Wektor VBL wpisywać bezpośrednio pod `$6c.w`.
  * **Tablica hunków (`hb`):** alokować min. **32 sloty** (`dcb.l 32,0`) dla wielosegmentowych plików wykonywalnych HUNK.
* **Programy bare-metal vs systemowe (`graphics.library` / `dos.library`):**
  * Kod bare-metal AGA (bez bibliotek systemowych) działa z `ws_KickSize = 0` (nie wymaga pliku ROM wewnątrz WHDLoad).
  * Programy wywołujące funkcje Kickstartu (np. `OpenLibrary("graphics.library")`, `AllocScreenBuffer`) wymagają zadeklarowania Kickstartu 3.1 w nagłówku `.slave` (`ws_KickSize = $00080000`, `ws_KickCRC = $ffff`, nazwa `"40068.A1200"`).
* **Struktura archiwum `.lha`:**
  * **Brak katalogu `S/`** (`S/startup-sequence` przełącza WHDBoot w tryb zwykłego CLI).
  * Podwójna ikona `WBPROJECT` (`Default Tool=WHDLoad`, `ToolTypes: SLAVE=<plik>.slave`, `NoMMU`): zarówno `Nazwa.info` w katalogu głównym archiwum, jak i `Nazwa/Nazwa.info` w podkatalogu.

---

## 2. Amiberry (Linux Flatpak / Desktop & Amiberry Lite 5.8.10)
* **Katalog Kickstartów WHDBoot (Flatpak):**
  `~/.var/app/com.blitterstudio.amiberry/data/amiberry/WHDBoot/save-data/Kickstarts/`
  Musi zawierać **prawdziwe pliki binarne ROM** (nie symlinki poza sandbox Flatpaka!) oraz odpowiadające im pliki `.RTB` (`kick40068.A1200` + `.RTB`, `kick39106.A1200` + `.RTB`, `kick40063.A600` + `.RTB`, `kick34005.A500` + `.RTB`, `kick33180.A500` + `.RTB`).
* **Uruchamianie z CLI (profil THEA1200 / A1200 68040 JIT):**
  `flatpak run --filesystem=home com.blitterstudio.amiberry --autoload plik.lha -s cpu_model=68040 -s cpu_speed=max -s cachesize=8192 -s immediate_blits=true -G`
* **Różnice Amiberry Desktop vs Amiberry Lite 5.8.10 (THEA1200):**
  Amiberry Lite na THEA1200 nie posiada automatycznych per-game presetów pełnego Amiberry — wszystkie niestandardowe ustawienia chipsetu i CPU należy przekazywać przez `whdload_db.xml`.

---

## 3. FS-UAE & WinUAE (Emulatory Desktopowe)
* **Format dystrybucji (`*_FSUAE.zip`):**
  Archiwum ZIP montowane jako dysk twardy (`--hard_drive_0=...`), zawierające plik wykonywalny HUNK oraz skrypt startowy **`S/startup-sequence`** (uruchamiający program bezpośrednio z AmigaDOS bez narzutu WHDLoad).
* **Zalecane profile sprzętowe (Amiga 1200 AGA):**
  * **Profil 3D / `640×480` High-Speed (`VectorEngine3D`, `Bad Apple`, `Median`, `Intrinsic Gravity`):**
    `--amiga_model=A1200 --cpu=68040 --jit_compiler=1 --chip_memory=2048 --fast_memory=8192` + Kickstart 3.1 rev 40.68 (`512 KB`).
  * **Profil Classic Cycle-Exact (`Fluke`, `Fluke 2` i dema wrażliwe na timing Copper/Blitter):**
    `--amiga_model=A1200 --cpu=68020 --jit_compiler=0 --chip_memory=2048 --fast_memory=8192`.
* **Ważne ograniczenia konfiguracji:**
  * Nigdy nie łączyć emulacji MMU (`68040` z MMU) z włączonym kompilatorem JIT (`jit_compiler=1`) — powoduje to niestabilność i wyłączenie JIT w FS-UAE/WinUAE.
  * W WinUAE należy włączyć *Cycle-exact (DMA/Memory)* dla dem `320×256` oraz *Immediate Blitter* / *JIT (Direct)* dla silników 3D `640×480`.
---

## 4. RetroArch (rdzeń `PUAE` / `puae_libretro`)
* **Obrazy Kickstart ROM w katalogu `system/` RetroArch:**
  Rdzeń `PUAE` wymaga umieszczenia plików ROM w katalogu `system/` RetroArch pod dokładnymi nazwami:
  * `kick40068.A1200` (`512 KB`, Kickstart 3.1 rev 40.68 — obowiązkowy dla AGA i wbudowanego WHDLoad)
  * `kick34005.A500` (`256 KB`, Kickstart 1.3) oraz `kick40063.A600` (`512 KB`, Kickstart 3.1 A600)
* **Obsługiwane formaty w `PUAE`:**
  * **Archiwa `.lha`:** rdzeń `PUAE` posiada wbudowany automatyczny kontener WHDLoad — uruchamia bezpośrednio nasze paczki `.lha` (bez katalogu `S/` i z poprawnym `.slave`).
  * **Archiwa `*_FSUAE.zip` / `.hdf`:** montowane jako dysk twardy AmigaDOS z automatycznym startem z `S/startup-sequence`.
* **Zalecane opcje rdzenia (`RetroArch Core Options` dla `PUAE`):**
  * `puae_model = "A1200"` (`2 MB Chip RAM` + `8 MB Fast RAM`, `puae_fpu = "68882"`).
  * **Dla silników 3D i dem `640×480` AGA (`VectorEngine3D`, `Bad Apple`, `Median`, `Intrinsic Gravity`):** `puae_cpu_compatibility = "normal"`, `puae_cpu_throttle = "1000.0"` (maksymalna prędkość CPU).
  * **Dla klasycznych dem `320×256` AGA (`Fluke`, `Fluke 2`):** `puae_cpu_compatibility = "cycle-exact"`, `puae_cpu_throttle = "0.0"` (natywny zegar A1200 `14 MHz`, zapobiega rozjechaniu efektów Coppera i Blittera).
  * **Obraz `640×480` Non-Interlaced:** ustawić `puae_gfx_autoresize = "enabled"` lub `puae_zoom_mode = "maximum"`, aby nie ucinało dolnych linii ekranu.
