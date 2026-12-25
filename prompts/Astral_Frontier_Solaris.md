# PROJEKT: Astral Frontier: Solaris AGA (THEA1200 Bare-Metal .HDF)
- Sciezka: `~/freespace2-thea1200` | Build: `python3 tools/build_fs2.py --profile thea1200 --lang all` | Wiki: `python3 tools/gen_wiki.py`.
- Model wykonania: Bootowalny dysk `.hdf` FFS (`DOS\1`, `stack 65536`) -> `sys_takeover` -> Bare-Metal AGA 640x480p + Paula 28 kHz (zero WHDLoad).
- Status potoku:
  1. [OK] Bare-Metal AGA (`freespace2.s`, `gfx_engine.i`): 640x480 Non-Interlace, 256 kolorow, `vec_cockpit_mode`.
  2. [OK] Audio Paula (`paula_hal.i`, `paula_mixer.i`): 28 150 Hz (`AUDxPER=126`), podwojne buforowanie DMA 8192 B.
  3. [OK] 32-bit C2P & Bufory (`c2p_chunky.i`, `fast_clear.i`): Kalms 32px -> 8x `move.l` do Chip RAM + 14-rejestrowe `movem.l`.
  4. [AKTYWNY] Silnik 3D (`aura3d_raster.i`, `vector_engine_unified.i`): pre-shifted UV+Z (`V*128`) wdrozone; kolejny cel: transformacje 3D i FPS na M68020.
  5. [NASTEPNY] Rozgrywka 6DoF (`fs2_flight.i`, `fs2_world.i`, `fs2_hud.i`, `fs2_ai.i`): pelna kampania i misje.
