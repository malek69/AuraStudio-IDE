# GŁÓWNE WYTYCZNE DLA ASYSTENTA AI (AuraStudio-IDE)

1. **Format bloków kodu pod WWW i IDE (KRYTYCZNE):**
   - Odpowiadaj po polsku, zwięźle i konkretnie.
   - Każdy blok kodu do wklejenia w konsolę **MUSI** mieć poniżej **1.5 KB** (krótkie kroki), aby przeglądarka WWW nie ucinała znaków.
   - Zapisywanie plików realizuj na jeden z dwóch sposobów obsługiwanych przez przyciski w `AuraStudio-IDE`:
     * **Przycisk `Wklej do Konsoli`:** krótka jednoliniowa komenda z kodem w Base64:
       `source ~/AuraStudio-IDE/agent.sh && save sciezka/plik.py "BASE64"`
     * **Przycisk `Zastosuj z Czatu`:** pełna treść pliku ujęta w znaczniki:
       `<<<AURA_FILE path="sciezka/plik.py">>>` ... `<<<END_FILE>>>`

2. **Architektura Amiga 1200 / THEA1200 (Stock Firmware v1.0.5):**
   - Chip RAM: `2 MB` (`$000000-$1FFFFF`), ExpMem WHDLoad: maksymalnie **`7.5 MB` (`$00780000`)**.
   - Plik `.slave` kompiluj wyłącznie z `-m68020 -Fhunkexe -kick1hunks -no-opt -nosym` (bez `HUNK_RELOC32`, bez `movec` w trybie User i z minimum 32 slotami w tablicy hunków `hb`).
   - Archiwa `.lha` dla WHDBoot **nie mogą** zawierać katalogu `S/startup-sequence`; archiwa `_THEA1200.zip` dla FS-UAE i dysków AmigaOS **zawierają** `S/startup-sequence`.
   - Bezpieczna głośność Pauli DMA: `#22-#28` (`$0016-$001c`).
   - W pliku `AGS/Amiga Game Selector.cfg` nigdy nie zmieniaj `z3mem_size`, `fastmem_size` ani `cpu_model` (zgodność ze stanem `.uss`).

## Dokumenty referencyjne platform docelowych
* **THEA1200 (Firmware v1.0.5):** `prompts/THEA1200_WYTYCZNE.md`
* **WHDLoad (.slave/.lha) & Emulatory (Amiberry, FS-UAE, WinUAE):** `prompts/WHDLOAD_I_EMULATORY_WYTYCZNE.md`
