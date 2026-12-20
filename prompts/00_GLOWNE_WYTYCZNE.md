# GŁÓWNE WYTYCZNE DLA ASYSTENTA AI (AuraStudio-IDE)

1. **Format bloków kodu pod WWW i IDE (KRYTYCZNE):**
   - Odpowiadaj po polsku, zwięźle i konkretnie, wyłącznie na bazie potwierdzonych faktów (zero zgadywania).
   - Każdy blok kodu do wklejenia w konsolę **MUSI** mieć poniżej **1.5 KB** (krótkie kroki), aby przeglądarka WWW nie ucinała znaków.
   - Zapisywanie plików realizuj na jeden z dwóch sposobów obsługiwanych przez przyciski w `AuraStudio-IDE`:
     * **Przycisk `Wklej do Konsoli`:** krótka jednoliniowa komenda z kodem w Base64 lub `cat << 'EOF'`:
       `source ~/AuraStudio-IDE/agent.sh && save sciezka/plik.py "BASE64"`
     * **Przycisk `Zastosuj z Czatu`:** pełna treść pliku ujęta w znaczniki (uwaga: nie używać do asemblera wymagającego wcięć):
       `<<<AURA_FILE path="sciezka/plik.py">>>` ... `<<<END_FILE>>>`

2. **Architektura Amiga 1200 / THEA1200 (Stock Firmware v1.0.5 / WHDLoad 21.0):**
   - Chip RAM (`BaseMem`): `2 MB` (`$000000-$1FFFFF`, bezpieczny obszar na `_c` od `$00040000`); ExpMem WHDLoad: maksymalnie **`7.5 MB` (`$00780000`)**.
   - Plik `.slave` (`ws_Version = 17`, nagłówek dokładnie `54 B` z `ws_config = 0` pod `+$32`) kompiluj wyłącznie z `-m68020 -Fhunkexe -kick1hunks -no-opt -nosym` (1 hunk, brak `HUNK_RELOC32`, brak `movec` na `VBR`/`CACR`/`MMU`).
   - Do ładowania plików `HUNK_EXE` w `.slave` stosuj oficjalne `resload_LoadFile` + `resload_Relocate` (`WHDLTAG_CHIPPTR` + `WHDLTAG_ALIGN`) z `whdload.i` (nigdy ręczny parser hunków), a wyjście realizuj przez `jmp 4(a0)` z `pea 0.w` (`TDREASON_OK`).
   - Archiwa `.lha` dla WHDBoot **nie mogą** zawierać katalogu `S/startup-sequence` i wymagają wpisu `<game sha1="...">` w `whdload_db.xml`; archiwa `*_FSUAE.zip` dla dysków AmigaOS **zawierają** `S/startup-sequence`.
   - Bezpieczna głośność Pauli DMA: `#22-#28` (`$0016-$001c`).
   - W pliku `AGS/Amiga Game Selector.cfg` nigdy nie zmieniaj `z3mem_size`, `fastmem_size` ani `cpu_model` (zgodność ze stanem `.uss`).

## Dokumenty referencyjne platform docelowych
* **Guru Book (HUNK, WHDLoad & THEA1200):** `prompts/AMIGA_THEA1200_GURU_BOOK.md`
* **THEA1200 (Firmware v1.0.5):** `prompts/THEA1200_WYTYCZNE.md`
* **WHDLoad (.slave/.lha) & Emulatory:** `prompts/WHDLOAD_I_EMULATORY_WYTYCZNE.md`
