PROFILES = {
    "THEA1200 v1.0.5 Hardware (68020 + 8MB Fast)": ("amiberry", "68020", False, "8192", "-s cpu_speed=max -s immediate_blits=true"),
    "A1200 Stock 14MHz Cycle-Exact (Amiberry)": ("amiberry", "68020", False, "8192", "-s cpu_speed=real -s cpu_cycle_exact=true -s blitter_cycle_exact=true"),
    "A1200 Blizzard 1230 68030 50MHz (Amiberry)": ("amiberry", "68030", False, "8192", "-s cpu_multiplier=4 -s immediate_blits=true"),
    "A1200 Turbo 68040 JIT + 16MB Z3 (Amiberry)": ("amiberry", "68040", True, "16384", "-s cpu_speed=max -s immediate_blits=true"),
    "A1200 Turbo 68030 JIT (FS-UAE .zip)": ("fsuae", "68030", True, "8192", "--amiga_model=A1200"),
    "RetroArch PUAE (WHDLoad .lha)": ("retroarch", "68020", False, "8192", "-L puae_libretro.so {art}"),
}

ARCH_RULES = "THEA1200 v1.0.5: Chip RAM 2MB | Fast RAM 8MB (ExpMem <= 7.5MB / $00780000) | 68020 AGA | .lha bez S/startup-sequence"
