# STANDARD SPRZETOWY THEA1200 & AGA 640x480p (.HDF)
- Build EXE: `vasmm68k_mot -m68020 -Fhunk` + `vlink -bamigahunk -mall -s` (Hunk 0 Fast RAM + Hunk 1 MEMF_CHIP dla audio DMA Pauli).
- Dystrybucja `.hdf`: bootowalna partycja FFS (`DOS\1`, `stack 65536` w `S/startup-sequence`), budowana przez `python3 tools/build_fs2.py --profile thea1200 --lang all`.
- AGA 640x480 Non-Interlace: `BEAMCON0=$0B88`, `BPLCON0=$8211`, `FMODE=$0003`, `HTOTAL=$0071`, `VTOTAL=$020C`, `DDFSTRT=$0018`, `DDFSTOP=$0060`, `DIWSTRT=$1A41`, `DIWSTOP=$FA91`, `DIWHIGH=$0100`.
- Optymalizacje M68020: 32-bit C2P Kalms (`8x move.l` / 32px), pre-shifted UV+Z (`V*128` na scanline), Paula 28 150 Hz (`AUDxPER=126`, podwojne buforowanie DMA).
- THEA1200 v1.0.5: CPU `68020`, `JIT: OFF`, Chip `2 MB`, Fast `8 MB` (`$200000-$9FFFFF`, zuzycie <= `7.5 MB`).
