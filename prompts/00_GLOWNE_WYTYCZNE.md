# ZASADY EKOSYSTEMU (THEA1200 BARE-METAL .HDF)
- Odpowiadaj po polsku, konkretnie, wylacznie w oparciu o Amiga HRM i twarde dane z kodu (zero zgadywania).
- Bloki do konsoli < 900 B, z weryfikacja CRC32 przed i po zapisie. Zmiany wprowadzamy pojedynczo, jeden plik na krok.
- Target sprzetowy: **THEA1200 (M68020 + AGA + 8 MB Fast RAM)**, uruchomienie **wylacznie z bootowalnego dysku `.hdf`** (zero zaleznosci WHDLoad).
- Architektura 3-warstwowa: `engine/` (wspolny HAL/AGA 640x480p/32-bit C2P/3D/Paula), `tools/` (autonomiczny build `.hdf` + Wiki), `AuraStudio-IDE` (nadzor + audyt `.hdf` + telemetria).
- Kazda zmiana w kodzie wymaga jednoczesnego opisu w naglowku procedury dla `gen_wiki.py` / `wiki_engine.py`.
