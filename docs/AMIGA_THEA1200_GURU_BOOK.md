# AMIGA 1200 & THEA1200 — GURU BOOK — BUDOWA PLIKÓW HUNK, WHDLOAD & THEA1200

> Kompletny podręcznik inżynieryjny oparty na specyfikacji AmigaOS NDK, oficjalnym `whdload.i` (v1.38 / WHDLoad 21.0) oraz architekturze fabrycznego **THEA1200 (Firmware v1.0.5 / Amiberry Lite)**.

---

## 1. Anatomia pliku wykonywalnego AmigaOS (`HUNK_EXE`)

Każdy program wykonywalny AmigaOS składa się ze strumienia 32-bitowych słów (*Big-Endian*) podzielonego na bloki zwane **hunkami**:

| Kod Hunku | Nazwa | Rola w pliku wykonywalnym |
| :--- | :--- | :--- |
| `$000003F3` | `HUNK_HEADER` | Nagłówek pliku: liczba hunków, zakres indeksów (`first..last`) oraz tablica rozmiarów (w długich słowach 32-bit). |
| `$000003E9` | `HUNK_CODE` | Kod maszynowy M68k (sekcje `code`). |
| `$000003EA` | `HUNK_DATA` | Zainicjalizowane dane (sekcje `data`, `data_c`, `data_p`). |
| `$000003EB` | `HUNK_BSS` | Niezainicjalizowane bufory (sekcje `bss`, `bss_c`, `bss_p`) — zajmują 0 B w pliku, wymagają wyzerowania w RAM przy ładowaniu. |
| `$000003EC` | `HUNK_RELOC32` | Tablica 32-bitowych przesunięć wewnątrz hunku, do których loader musi dodać adres bazowy docelowego hunku. |
| `$000003F2` | `HUNK_END` | Znacznik końca bieżącego hunku. |

### Flagi typu pamięci w tablicy rozmiarów `HUNK_HEADER` (bity 31..30)
W tablicy rozmiarów w `HUNK_HEADER` dwa najstarsze bity określają typ pamięci wymagany dla danej sekcji:
* **`$40000000` (bit 30 = `MEMF_CHIP`):** Sekcje z sufiksem `_c` (`data_c`, `bss_c`). **Muszą** trafić do Chip RAM (`< $200000`), ponieważ układy specjalne (**Copper, Blitter, Paula, bitplany AGA**) mają dostęp DMA wyłącznie do Chip RAM.
* **`$80000000` (bit 31 = `MEMF_FAST`) lub `0` (`MEMF_PUBLIC`):** Kod (`code`) oraz dane/bufory CPU (`data_p`, `bss_p`). Powinny trafić do **Fast RAM / ExpMem**, gdzie procesor 68040 + JIT wykonuje je z pełną szybkością bez rywalizacji o szynę Chip RAM z DMA ekranu AGA.

### Kompilacja `vasmm68k_mot`
* **Główny program (`VECTOR_ENGINE`):**
  ```bash
  vasmm68k_mot -m68040 -Fhunkexe -kick1hunks -nosym -I. main.s -o VECTOR_ENGINE
  ```
* **Plik `.slave` (WHDLoad):**
  ```bash
  vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -no-opt -nosym -I. whdload_slave.s -o Nazwa.slave
  ```
  **Krytyczne:** Plik `.slave` **musi składać się z dokładnie jednego hunku** (`section code,code`) i być **w 100% PC-relatywny** (zero `HUNK_RELOC32`). Pominięcie `-no-opt` lub użycie adresowania absolutnego generuje `HUNK_RELOC32`, przez co WHDLoad odrzuca plik `.slave`.

---

## 2. Limity sprzętowe Amiga 1200 i THEA1200 (Stock v1.0.5)

* **Chip RAM (`BaseMem`):** dokładnie **`2 MB`** (`$00000000 – $001FFFFF`).
  * `$00000000 – $00000FFF`: Wektory wyjątków CPU i niskie struktury systemowe (nie nadpisywać bez potrzeby).
  * `$00001000`: Pusta instrukcja Coppera (`$FFFFFFFE`) ustawiana przez WHDLoad.
  * `$00040000 – $001F0000`: Bezpieczny obszar na dane `_c` (bitplany AGA 640×480 8 bpl = 614 400 B, listy Coppera, moduły `.MOD`).
  * `$001FFC00 – $00200000`: Domyślny stos `USP` i `SSP` ustawiany przez WHDLoad przy starcie `.slave`.
* **Expansion RAM (`ws_ExpMem`):** na fabrycznym THEA1200 v1.0.5 maksymalna bezpieczna wartość to **`7.5 MB` (`$00780000`)**. Próba żądania pełnych `8 MB` (`$00800000`) lub więcej kończy się błędem alokacji WHDLoad.
* **Tryb procesora w `.slave`:**
  * WHDLoad wywołuje `ws_GameLoader` w trybie **Supervisor (`SR = $2000`)**, ale rejestry uprzywilejowane (`VBR`, `CACR`, `TC`, `CRP`, `URP`, `PCR`) są **prywatne dla WHDLoad i nie wolno ich modyfikować instrukcją `movec`** (powoduje wyjątek `Privilege Violation` / `Illegal Instruction` na 68040).
  * Do czyszczenia pamięci podręcznej CPU służy wyłącznie funkcja **`resload_FlushCache`** (`jsr 116(a2)`), bezpieczna na każdym CPU od 68000 do 68060.
  * FPU nie jest inicjalizowane przez WHDLoad — obliczenia 3D wykonuj na stałoprzecinkowych operacjach całkowitych 68020/68040 (`muls.l`, `divs.l`, tablice LUT).
* **Audio Paula DMA:** Bezpieczny zakres głośności kanałów (`AUDxVOL`) to **`#22 – #28` (`$0016 – $001C`)** (zapobiega przesterowaniu przetwornika PWM/HDMI w THEA1200).

---

## 3. Budowa WHDLoad `.slave` zgodnie z `whdload.i` (v1.38)

### Nagłówek `WHDLoadSlave` (`ws_Version = 17`)
Jeśli ustawiasz `ws_Version >= 16`, **musisz** zainicjalizować wszystkie pola aż do `ws_kickcrc` włącznie (a dla `v17` także `ws_config`):

| Offset | Rozmiar | Pole | Wymagana wartość |
| :--- | :--- | :--- | :--- |
| `+0` | 4 B | `ws_Security` | `moveq #-1,d0` / `rts` (`$70FF4E75`) |
| `+4` | 8 B | `ws_ID` | `"WHDLOADS"` |
| `+12` | 2 B | `ws_Version` | `17` |
| `+14` | 2 B | `ws_Flags` | `$1032` (`WHDLF_NoError` `$02` \| `Req68020` `$10` \| `ReqAGA` `$20` \| `ClearMem` `$1000`) |
| `+16` | 4 B | `ws_BaseMemSize` | `$00200000` (`2 MB` Chip RAM) |
| `+20` | 4 B | `ws_ExecInstall` | `0` (obsolete) |
| `+24` | 2 B | `ws_GameLoader` | `_start-ws` (16-bit offset relatywny do `ws`) |
| `+26` | 2 B | `ws_CurrentDir` | `0` |
| `+28` | 2 B | `ws_DontCache` | `0` |
| `+30` | 1 B | `ws_keydebug` | `0` |
| `+31` | 1 B | `ws_keyexit` | `$59` (klawisz `F10`) |
| `+32` | 4 B | `ws_ExpMem` | `$00780000` (`7.5 MB` — WHDLoad nadpisuje to pole **adresem** przydzielonej pamięci!) |
| `+36` | 6 B | `ws_name/copy/info` | 3 × 16-bit offsety relatywne do `ws` |
| `+42` | 10 B | `ws_kick*` + `ws_config` | `0` (wymagane przy `ws_Version = 17`) |

### Zweryfikowane offsety funkcji w tablicy skoków `resload` (`A0` przy wejściu)
**Złota zasada:** Nigdy nie pisz własnego parsera hunków w `.slave`. Użyj wbudowanych funkcji `resload_LoadFile` oraz `resload_Relocate`:

| Offset (`dec` / `hex`) | Funkcja | Argumenty i działanie |
| :--- | :--- | :--- |
| `4` (`$04`) | `resload_Abort` | Wywołuj przez `jmp 4(a0)` ze stosem `(a7) = TDREASON_OK` (`0` = czyste wyjście do menu). |
| `8` (`$08`) | `resload_LoadFile` | `A0` = nazwa pliku (relatywna, bez `:` i `/`), `A1` = adres docelowy (`ws_ExpMem`). |
| `52` (`$34`) | `resload_LoadFileOffset` | `D0` = rozmiar, `D1` = offset, `A0` = nazwa, `A1` = cel. |
| `whdload.i` (`resload_Relocate`) | `resload_Relocate` | `A0` = adres załadowanego pliku w `ExpMem`, `A1` = wskaźnik do listy tagów (`WHDLTAG_*`). |
| `116` (`$74`) | `resload_FlushCache` | Czyści I-Cache i D-Cache (`cpusha bc` na 68040) — zachowuje wszystkie rejestry. |

### Wzorcowe ładowanie pliku wykonywalnego w `.slave`
```assembly
	move.l	ws_exp(pc),a3		; adres przydzielonego ExpMem
	lea	_exe_name(pc),a0
	move.l	a3,a1
	jsr	8(a2)			; resload_LoadFile -> ExpMem

	move.l	a3,a0			; plik wykonywalny w ExpMem
	clr.l	-(a7)			; TAG_DONE
	move.l	#$00040000,-(a7)	; bezpieczny start Chip RAM dla sekcji _c
	pea	$80000001		; WHDLTAG_CHIPPTR
	pea	8.w			; wyrównanie 8 bajtów (zgodne z AllocMem)
	pea	$80000003		; WHDLTAG_ALIGN
	move.l	a7,a1
	jsr	(resload_Relocate,a2)			; resload_Relocate (rozdziela CHIP/FAST, zeruje BSS, czyści cache)
	add.w	#20,a7

	jsr	(a3)			; uruchomienie programu w ExpMem
	pea	0.w			; TDREASON_OK
	move.l	rl(pc),a0
	jmp	4(a0)			; resload_Abort -> powrót do menu THEA1200
```

---

## 4. Pakowanie archiwum `.lha` i konfiguracja THEA1200 / Amiberry

### Struktura archiwum `.lha` pod WHDBoot
1. **Brak katalogu `S/`:** Archiwum `.lha` **nie może** zawierać `S/startup-sequence` (obecność `S/` przełącza WHDBoot w tryb zwykłego dysku AmigaDOS/CLI i pomija `.slave`).
2. **Wymagane drzewo katalogów wewnątrz `.lha`:**
   ```text
   NazwaKatalogu/
     NazwaProgramu          (plik wykonywalny HUNK_EXE)
     NazwaKatalogu.slave    (plik WHDLoad Slave, 1 hunk, 0 relokacji)
     NazwaKatalogu.info     (ikona WBPROJECT, Default Tool=WHDLoad, ToolTypes: SLAVE=NazwaKatalogu.slave, NoMMU)
   NazwaKatalogu.info       (ikona katalogu na poziomie głównym)
   ```
3. **Wpis w `THEA1200/whdboot/game-data/whdload_db.xml`:**
   Aby THEA1200 / Amiberry uruchomił produkcję AGA 640×480 z pełną prędkością zamiast domyślnego powolnego trybu `68020` bez JIT, dopisz wpis `<game>` z dokładnym hashem `sha1` pliku `.lha` przed tagiem `</whdbooter>`:
   ```xml
   <game filename="NazwaPlikuLHA_BezRozszerzenia" sha1="40_ZNAKOW_SHA1">
     <name>Nazwa Produkcji</name>
     <subpath>NazwaKatalogu</subpath>
     <slave_count>1</slave_count>
     <slave_default>NazwaKatalogu.slave</slave_default>
     <slave number="1"><filename>NazwaKatalogu.slave</filename><custom></custom></slave>
     <hardware>PRIMARY_CONTROL=JOYSTICK
PORT0=MOUSE
PORT1=JOYSTICK
CPU=68040
CHIPSET=AGA
FAST_RAM=8
JIT=TRUE
</hardware>
   </game>
   ```
   *(Uwaga: klasyczne dema wrażliwe na taktowanie CPU/Blittera — jak seria Fluke — wymagają `CPU=68020` i `JIT=FALSE`.)*

---

## 5. Standard WHDLoad vs Ograniczenia THEA1200 i cięcie dużych produkcji

### Podział źródeł (co jest standardem WHDLoad, a co ograniczeniem THEA1200)
* **Oficjalny standard WHDLoad (`whdload.i` v1.38 / WHDLoad 21.0):**
  * Struktura nagłówka `WHDLoadSlave` (`54 B` dla `ws_Version = 17`, w tym pole `ws_config = 0` na końcu).
  * Plik `.slave` złożony z dokładnie **1 hunku** i **0 relokacji** (`vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -no-opt -nosym`).
  * Wywołania `resload_LoadFile` (`8(a2)`), `(resload_Relocate,a2)`, `(resload_FlushCache,a2)`, `resload_Abort` (`4(a0)`) oraz zakaz używania instrukcji `movec` na rejestrach `VBR`, `CACR` i `MMU`.
* **Specyfika THEA1200 (Retro Games Ltd., Firmware v1.0.5):**
  * **Warstwa nadzorcza Manhattan + Amiberry Lite 5.8.10:** brak automatycznych presetów per-game znanego z pełnego Amiberry — profil sprzętowy (`CPU=68040`, `JIT=TRUE`, `CHIPSET=AGA`) wymusza się wpisem w `whdload_db.xml` dopasowanym po sumie **`sha1`** pliku `.lha`.
  * **Kickstart 3.1 (rev 40.68):** Manhattan twardo wymusza wbudowany ROM przy każdym uruchomieniu (nadpisanie ROM w `.uae` jest cofane). Oficjalny pakiet *THEA1200 WHDLoad Package v1.0.0* dostarcza pliki `.RTB`, z których konsola sama generuje obrazy ROM przy pierwszym starcie WHDBoot.
  * **Sufit `ws_ExpMem <= $00780000` (`7.5 MB`):** w fabrycznym profilu `.uae` skonfigurowane jest `8 MB` Fast RAM, z czego ok. `0.5 MB` rezerwuje sam WHDLoad.
  * **Tryb `640×480` Non-Interlaced AGA (bez `intuition.library`):** `BPLCON0 = $8210`, `DIWSTOP = $1cc1`, `BPL1MOD = $0050`, `BPL2MOD = $0050` (`240 × 160 B = 38 400 B` na bitplan).
  * **Amiga Game Selector (AGS):** plik `AGS/Amiga Game Selector.cfg` jest powiązany ze stanem `.uss` — nie zmieniać `chipmem_size`, `fastmem_size`, `z3mem_size`, `mbresmem_size`, `cpu_model` ani `gfx_linemode=double2`. Bezpieczne przyspieszenie: `cpu_throttle=0.0`, `amiberry.cpu_idle=0`, `amiberry.save_state_on_exit=false`. Folder `AGS/SHARED/` montuje się jako `DH9:SHARED`.
  * **Nośniki i sieć:** pendrive USB z tablicą **MBR** (FAT32/exFAT), maks. **255 plików** w katalogu; działają obrazy `.iso`/`.cue` w `CD0:` oraz `.adf` przez *System Manager*, a sieć działa przez USB-Serial (`serial.device` + *Roadshow*/*Miami*) lub modem Wi-Fi ESP32/ESP8266.

### Jak dzielić („ciąć”) produkcje przekraczające 7.5 MB ExpMem + 2 MB Chip RAM
1. **Oddzielenie rdzenia silnika od zasobów:** plik wykonywalny zawiera wyłącznie kod oraz stałe bufory robocze (podwójny bufor ekranu AGA w Chip RAM + bufor na jedną bieżącą scenę w ExpMem), a kolejne sceny lub klatki trafiają do osobnych plików (`part1.bin`, `part2.bin`) lub kontenera (`stream.pak`).
2. **Strumieniowanie przez `(resload_LoadFileOffset,a2)`:** `.slave` udostępnia silnikowi funkcję wczytującą wycinek pliku (`D0` = długość, `D1` = offset, `A0` = nazwa pliku, `A1` = adres bufora), wielokrotnie nadpisując ten sam obszar RAM.
3. **Timing doczytywania z USB:** pliki przekraczające wolny RAM nie są buforowane przez Preload WHDLoad — doczytywanie z USB wstrzymuje na chwilę przerwania, więc wykonuj je wyłącznie **pomiędzy scenami**, nigdy wewnątrz pętli 50 FPS.

## Zweryfikowane wytyczne budowania paczek .lha (WHDLoad / THEA1200 v1.0.5)
- **Kodowanie nagłówków NDK / `whdload.i`:** pliki nagłówkowe Amiga NDK i `whdload.i` używają kodowania **ISO-8859-1 (`latin-1`)** (znak `©` = `0xa9`). W skryptach Pythona zawsze otwieraj je z `encoding="latin-1"`.
- **Wymagane makra NDK:** do kompilacji oficjalnego `whdload.i` w `vasm` wymagane są definicje struktur w `exec/types.i` (`STRUCTURE`, `STRUCT`, `RPTR`, `UWORD`, `ULONG`, `APTR`, `LABEL`) oraz makra wyliczeniowe w `utility/tagitem.i` (`TAG_USER`, `ENUM`, `EITEM`). Pozostałe pliki `INCLUDE` z `whdload.i` mogą być pustymi stubami.
- **Kompilacja `.slave` (brak relokacji i zakaz `movec` / `resload_SetCACR` pod JIT):**
  - Kompiluj `whdload_slave.s` flagami `vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -no-opt -nosym`.
  - **NIE wywołuj `resload_SetCACR` ani instrukcji `movec`** w `.slave` — w trybie `THEA1200 v1.0.5 (68040 + JIT)` zmiana `CACR` wywołuje wyjątek WHDLoad i powrót do AmigaDOS.
- **Pamięć i format archiwum:**
  - Ustaw `ws_Version = 17` oraz `ws_ExpMem = $00780000` (7.5 MB; na THEA1200 / Amiberry mapowane w przestrzeni 32-bitowej `$40000000` przy `z3mem_size=16`).
  - Paczka **`.lha`** (dla WHDBoot / Amiberry / THEA1200) **NIE może zawierać `S/startup-sequence`** — musi mieć strukturę `NazwaGry/NazwaGry.slave`, `NazwaGry/NazwaGry.info`, `NazwaGry.info` oraz binaria.
  - Paczka **`_FSUAE.zip`** (dla FS-UAE) **MUSI zawierać `S/startup-sequence`** uruchamiający bezpośrednio plik wykonywalny.
