## 1. Oficjalny Standard WHDLoad (`whdload.i`)
* **Kompilacja `.slave`:** `vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -no-opt -nosym -I. whdload_slave.s -o Nazwa.slave` (pojedynczy hunk bez relokacji `$03EC`).
* **Nagłówek `SLAVE_HEADER` (`whdload.i` v17):**
  * `ws_Version = 17` (wymaga `RPTR ws_config` na końcu przed stringami).
  * `ws_Flags = WHDLF_NoError|WHDLF_EmulTrap|WHDLF_ReqAGA|WHDLF_ClearMem`.
  * `ws_BaseMemSize = $00200000` (2 MB Chip RAM), `ws_ExpMem <= $00600000`–`$00780000` (Z2 Fast RAM).
* **Relokacja `resload_Relocate` (`whdload.i`):**
  * Relokacja w miejscu (`source=destination`) z `WHDLTAG_CHIPPTR` wymaga braku dużych sekcji `HUNK_BSS` (`$03EB > 256 KB`) w pliku `HUNK_EXE` — duże bufory deklaruj jako `data_p` (`$03EA`).
  * Po relokacji bez `WHDLTAG_LOADSEG` kod pierwszego hunku zaczyna się za tablicą rozmiarów nagłówka (`20 + N*4 + 8`).

## 2. Amiberry & THEA1200 v1.0.5
* **Sprzęt:** CPU `68020`, `JIT: OFF`, Chip RAM `2 MB`, Fast RAM `8 MB`.
* **Paczki:** `.lha` (WHDLoad, bez `S/startup-sequence`, dwie ikony `.info`) oraz `*_FSUAE.zip` (AmigaDOS, z `S/startup-sequence`).
