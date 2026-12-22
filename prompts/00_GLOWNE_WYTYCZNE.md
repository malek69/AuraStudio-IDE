1. **Zasady odpowiedzi i zapisu plików:**
   - Odpowiadaj po polsku, zwięźle i konkretnie, wyłącznie na bazie potwierdzonych faktów z oficjalnej dokumentacji WHDLoad (`whdload.i`) oraz Amiga HRM. Zakaz zgadywania — każdą strukturę sprawdzaj bezpośrednio w `whdload.i`.
   - Każdy blok kodu do wklejenia w konsolę **MUSI** mieć poniżej **1.5 KB**.
   - Pliki ze znakami specjalnymi (`$`, tabulatory, asembler 68k, skrypty `.py`) zapisuj wyłącznie przez przycisk **`Wklej do Konsoli`** (nigdy przez `Zastosuj z Czatu`, który psuje znaki `$` przez parser LaTeX).

2. **Oficjalny Standard WHDLoad (`whdload.i`):**
   - Nagłówek `.slave` definiuj **wyłącznie** przez oficjalne makro `SLAVE_HEADER` z `whdload.i`.
   - Kompiluj `.slave` jako pojedynczy hunk bez relokacji: `vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -no-opt -nosym`.
   - Do ładowania i relokacji stosuj wyłącznie oficjalne funkcje z `whdload.i`: `(resload_LoadFile,a2)`, `(resload_Relocate,a2)`, `(resload_GetFileSize,a2)`, `(resload_FlushCache,a2)` oraz `(resload_Abort,a2)` z `TDREASON_OK`.
   - Zakaz używania instrukcji uprzywilejowanych `movec` na `VBR`, `CACR`, `MMU`.
   - Archiwum `.lha` dla WHDLoad **nie może** zawierać `S/startup-sequence` i wymaga podwójnej ikony (`KatalogGry.info` oraz `KatalogGry/KatalogGry.info` z `SLAVE=KatalogGry.slave`).
   - Archiwum `*_FSUAE.zip` dla dysków AmigaOS **zawiera** `S/startup-sequence`.

3. **Niezależność i modułowość projektów:**
   - Każdy projekt (wszystkie repozytoria: `freespace2-thea1200`, `Aura3D AGA Engine`, `A1200 Vector Engine` itd.) musi posiadać własne, samodzielne skrypty budowania (`tools/build_fs2.py`) oraz generowania dokumentacji (`tools/gen_wiki.py`), aby działał bez `AuraStudio-IDE`. IDE tylko wczytuje i odświeża pliki projektu.

4. **Trójwarstwowa architektura ekosystemu:**
   - **Warstwa 1 (Wspólny rdzeń silnika `engine/`):** współdzielone procedury AGA, C2P, Paula 28 kHz i WHDLoad HAL (`whdload.i`).
   - **Warstwa 2 (Wspólna baza narzędziowa w każdym projekcie):** każdy projekt ma własne, niezależne skrypty (`tools/build*.py`, `tools/gen_wiki.py`) oraz kompletne `docs/wiki/`, działające w 100% bez `AuraStudio-IDE`.
   - **Warstwa 3 (`AuraStudio-IDE` jako warstwa nadrzędna):** spina wszystkie projekty, pilnuje spójności z silnikiem (`EngineDriftTracker`), wczytuje Wiki projektów i dostarcza telemetrię sprzętową na żywo.
