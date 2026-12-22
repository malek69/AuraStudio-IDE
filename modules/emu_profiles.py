PROFILES = {
    "THEA1200 v1.0.5 Standard (Amiberry 68040 JIT)": ("amiberry", "68040", True, "8192", "-s cpu_speed=max -s immediate_blits=true"),
    "A1200 Stock 14MHz Cycle-Exact (Amiberry)": ("amiberry", "68020", False, "8192", "-s cpu_speed=real -s cpu_cycle_exact=true -s blitter_cycle_exact=true"),
    "A1200 Blizzard 1230 68030 50MHz (Amiberry)": ("amiberry", "68030", False, "8192", "-s cpu_multiplier=4 -s immediate_blits=true"),
    "A1200 Turbo 68030 JIT (FS-UAE .zip)": ("fsuae", "68030", True, "8192", "--amiga_model=A1200"),
    "A1200 Baremetal 68020 (FS-UAE .zip)": ("fsuae", "68020", False, "4096", "--amiga_model=A1200 --accuracy=1"),
    "RetroArch PUAE (WHDLoad .lha)": ("retroarch", "68020", False, "8192", "-L puae_libretro.so {art}"),
}

ARCH_RULES = "THEA1200 v1.0.5: Chip RAM 2MB | ExpMem <= 7.5MB ($00780000) | .slave bez HUNK_RELOC32 i movec | .lha bez S/startup-sequence | .zip z S/startup-sequence"
