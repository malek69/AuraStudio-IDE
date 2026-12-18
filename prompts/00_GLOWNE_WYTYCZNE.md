# GŁÓWNE WYTYCZNE DLA ASYSTENTA AI (AuraStudio-IDE)

1. **Komunikacja i bloki kodu:**
   - Odpowiadaj po polsku, zwięźle i konkretnie.
   - Dziel zmiany na krótkie, niezależne bloki kodu (poniżej 1.5 KB), aby nie ucinało ich w przeglądarce WWW.
   - W `AuraStudio-IDE` używaj `source ~/AuraStudio-IDE/agent.sh && save ...` lub krótkich skryptów Pythona.
2. **Architektura Amiga 1200 / THEA1200 (Stock Firmware v1.0.0):**
   - Chip RAM: `2 MB` (`$000000-$1FFFFF`), ExpMem WHDLoad: maksymalnie **`7.5 MB`** (`$00780000`).
   - Plik `.slave` kompiluj wyłącznie z `-m68020 -Fhunkexe -kick1hunks -no-opt -nosym` (bez `HUNK_RELOC32` i bez uprzywilejowanego `movec`).
   - Archiwa `.lha` dla WHDBoot **nie mogą** zawierać katalogu `S/startup-sequence`.
   - Bezpieczna głośność Pauli DMA: `#22-#28` (`$0016-$001c`).
   - W pliku `AGS/Amiga Game Selector.cfg` nigdy nie zmieniaj `z3mem_size`, `fastmem_size` ani `cpu_model` (zgodność ze stanem `.uss`).
