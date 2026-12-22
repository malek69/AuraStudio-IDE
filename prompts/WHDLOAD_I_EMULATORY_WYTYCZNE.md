## 1. Oficjalny Standard WHDLoad (`whdload.i`)
* **Kompilacja `.slave`:**
  `vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -no-opt -nosym -I. whdload_slave.s -o Nazwa.slave`
  Flaga `-no-opt` jest obowiązkowa, aby `vasm` nie generował hunku `HUNK_RELOC32` (`$03EC`) w pliku `.slave`.
* **Dokładna struktura `SLAVE_HEADER` (`whdload.i`):**
  * `ws_Security` (`$70ff4e75`) + `ws_ID` (`"WHDLOADS"`) — generowane przez makro `SLAVE_HEADER`.
  * `ws_Version` (UWORD): `16` (kończy się na `ws_kickcrc`) lub `17` (wymaga dodatkowego pola `RPTR ws_config` na końcu przed stringami!).
  * `ws_Flags` (UWORD): `WHDLF_NoError|WHDLF_EmulTrap|WHDLF_ReqAGA|WHDLF_ClearMem`.
  * `ws_BaseMemSize` (ULONG): `$00200000` (2 MB Chip RAM).
  * `ws_ExecInstall` (ULONG): `0`.
  * `ws_GameLoader`, `ws_CurrentDir`, `ws_DontCache` (3x RPTR).
  * `ws_keydebug` (`$58`), `ws_keyexit` (`$59`).
  * `ws_ExpMem` (ULONG): `$00780000` (7.5 MB — maksymalny ciągły blok Z2 Fast RAM w THEA1200 i Amiberry 8 MB).
  * `ws_name`, `ws_copy`, `ws_info` (3x RPTR).
  * Pola v16+: `ws_kickname` (RPTR), `ws_kicksize` (ULONG), `ws_kickcrc` (UWORD).
  * Pole v17+: `ws_config` (RPTR — wymagane przy `ws_Version = 17`!).
* **Zasady `resload_Relocate` (`whdload.i`):**
  * `resload_Relocate` z tagiem `WHDLTAG_CHIPPTR` **nie obsługuje** wielosekcyjnych plików `HUNK_EXE` zawierających duże sekcje `HUNK_BSS` (`> 256 KB`) przy relokacji w miejscu (zgłasza `Error during resload_Relocate ... at offset $0`).
  * **Rozwiązanie A (Programy systemowe `graphics`/`intuition`/`dos` z dużym `BSS`, np. `AstralFrontier`):** oficjalny **`KickEmu` (`kick31.s` z `ws_KickSize = $00080000`, `ws_KickName = "40068.A1200"`, `ws_KickCRC = $ffff`)**, gdzie Kickstart 3.1 ładuje plik przez `dos.library/LoadSeg()`.
  * **Rozwiązanie B (Czysty bare-metal bez Kickstartu):** główny plik wykonywalny ma wyłącznie 2 hunki (`CODE` w `ExpMem` + `DATA_C` w Chip RAM) bez sekcji `HUNK_BSS` (bufory robocze adresowane względnie za końcem `CODE` wewnątrz `ws_ExpMem`).

## 2. Amiberry & FS-UAE (THEA1200 v1.0.5)
* **THEA1200 Hardware:** Chip RAM 2 MB + Fast RAM 8 MB (`ExpMem <= 7.5 MB`), CPU `68020` bez JIT (`JIT: OFF`).
* **Katalog Kickstartów Amiberry Flatpak:** `~/.var/app/com.blitterstudio.amiberry/data/amiberry/WHDBoot/save-data/Kickstarts/` (`kick40068.A1200` + `kick40068.A1200.RTB`).
* **Paczki:** `.lha` (WHDLoad, bez `S/startup-sequence`, dwie ikony `.info`) oraz `*_FSUAE.zip` (AmigaDOS, z `S/startup-sequence`).
