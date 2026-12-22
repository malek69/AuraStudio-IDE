## 1. Oficjalny Standard WHDLoad (`whdload.i`)
* **Kompilacja `.slave` w `vasmm68k_mot`:**
  `vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -no-opt -nosym -I. slave.s -o Nazwa.slave`
  Flaga **`-no-opt`** jest obowiązkowa — brak tej flagi generuje sekcję relokacji `HUNK_RELOC32` (`$03EC`), przez co WHDLoad odrzuca plik komunikatem `Slave is illegal, contains relocations`.
* **Nagłówek `SLAVE_HEADER` (`whdload.i`, `ws_Version = 17`):**
  * Używaj wyłącznie oficjalnego makra `SLAVE_HEADER` z `whdload.i` (`WHDLF_NoError|WHDLF_Req68020|WHDLF_ReqAGA|WHDLF_ClearMem`).
  * Nigdy nie pisz własnego parsera hunków — używaj wyłącznie `(resload_LoadFile,a2)`, `(resload_Relocate,a2)` (`WHDLTAG_CHIPPTR`, `WHDLTAG_ALIGN`), `(resload_FlushCache,a2)` oraz `(resload_Abort,a0)` z `TDREASON_OK`.
  * Zakaz używania instrukcji uprzywilejowanych `movec` na `VBR`/`CACR`/`MMU` w trybie użytkownika.
* **Programy systemowe (`graphics.library` / `intuition.library` / `dos.library`):**
  * Programy wywołujące biblioteki AmigaOS 3.1 muszą zadeklarować Kickstart 3.1 w `SLAVE_HEADER` (`ws_KickSize = $00080000`, `ws_KickName = "40068.A1200"`, `ws_KickCRC = $ffff`). WHDLoad automatycznie mapuje wtedy ROM 3.1 (`kick40068.A1200` + `.RTB`) i przekierowuje wywołania `dos.library` na katalog gry.
* **Struktura archiwum `.lha`:**
  * Brak katalogu `S/` (`S/startup-sequence` przełącza WHDBoot w tryb zwykłego CLI).
  * Podwójna ikona `WBPROJECT` (`Default Tool=WHDLoad`, `ToolTypes: SLAVE=<plik>.slave`): zarówno `Nazwa.info` w katalogu głównym archiwum, jak i `Nazwa/Nazwa.info` w podkatalogu.

---

## 2. Amiberry & FS-UAE / WinUAE
* **Katalog Kickstartów WHDBoot (Amiberry Flatpak):**
  `~/.var/app/com.blitterstudio.amiberry/data/amiberry/WHDBoot/save-data/Kickstarts/`
  Musi zawierać binarne obrazy ROM oraz odpowiadające im pliki `.RTB` (`kick40068.A1200` + `kick40068.A1200.RTB`).
* **Format `*_FSUAE.zip`:**
  Archiwum ZIP montowane jako dysk twardy (`--hard_drive_0=...`), zawierające plik wykonywalny HUNK oraz skrypt startowy `S/startup-sequence`.
