# PROJEKT: Astral Frontier: Solaris (PL/EN)
- **Ścieżka:** `~/freespace2-thea1200`
- **Budowanie paczek PL/EN:** `cd ~/freespace2-thea1200 && python3 tools/build_fs2.py --lang all`
- **Status obecny:**
  * Wersja AmigaDOS (`AstralFrontier_Solaris_AGA_PL_FSUAE.zip` / `EN_FSUAE.zip`) **działa w pełni** na FS-UAE (AGA 640x480, kampania, audio Paula 28 kHz).
  * Wersja WHDLoad (`.lha`) wymaga przejścia na oficjalny **`KickEmu 3.1` (`40068.A1200`)** lub scalenia sekcji `HUNK_BSS` (`fastram_bss` 1.72 MB, `fastram_zbuf` 654 KB) poza nagłówek `HUNK_BSS`, ponieważ `resload_Relocate` nie relokuje w miejscu plików `HUNK_EXE` z dużymi sekcjami `HUNK_BSS`.
- **Dokumentacja bazowa:** `prompts/WHDLOAD_I_EMULATORY_WYTYCZNE.md`
