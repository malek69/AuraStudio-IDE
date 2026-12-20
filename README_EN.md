[ Polski](README.md) | **English**

# AuraStudio-IDE

Modular Low-Code & Visual Game Creation IDE for **CachyOS KDE (Wayland)**, **Aura3D**, **Vector Engine**, **THEA1200 / Amiga ADA**, and **Twitch Live** streaming.

## Core Modules
- - **Zero-Clipboard AI Bridge (No wl-copy):** Direct micro-module disk writes from embedded AI chat with automatic Git Time Machine backups.
- - **Build & Release Matrix:** One-click builds across multiple hardware presets (.zip / .lha) and USB deploy for **THEA1200**).
- - **Emulator Telemetry (FS-UAE / WinUAE Linux):** Live CPU, JIT, RAM,  Kickstart, FPS hud, and automatic crash catching.
- - **Universal 3D & Texture Studio:** Side-by-Side mod import (.POF/.DDS vs AGA .MSH), one-click mesh repair, ADA 256-color palette, and Paula 28 kHz ship audio packs.
- - **GitHub Docs & Release:** Automatic PL/EN README, CHANGELOG, and ROADMAP keeping across all connected repositories.

## THEA1200 v1.0.5 LHA Converter / Updater & Emulator Guidelines

* **GUI & CLI Tool (`tools/thea1200_lha_updater.py` & `tools/thea1200_lha_converter.py`):** batch repair and conversion of `.lha` / `.zip` archives for **THEA1200 (Firmware v1.0.5)** and **Amiberry WHDBoot** (`ExpMem <= 7.5 MB`, strips `S/startup-sequence`, builds relocation-free `-no-opt` `.slave`, patches `movec vbr`, generates dual `WBPROJECT` icons, and updates **SHA-1** entries in `whdload_db.xml`).
* **Binary Releases (`releases/`):** `THEA1200_LHA_Fixer_Multiplatform.zip`, `THEA1200_LHA_Fixer.exe`, and native AmigaOS tool `amiga_tool/THEA1200Fixer`.
* **Target Platform Guidelines:**
  * [THEA1200 (Firmware v1.0.5 / Amiberry Lite 5.8.10) Guidelines](docs/THEA1200_WYTYCZNE.md)
  * [WHDLoad (.SLAVE/.LHA) & All Emulators Guide (Amiberry, FS-UAE, WinUAE, RetroArch PUAE)](docs/WHDLOAD_I_EMULATORY_WYTYCZNE.md)
