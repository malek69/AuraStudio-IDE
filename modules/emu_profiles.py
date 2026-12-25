PROFILES = {
    "THEA1200 v1.0.5 Hardware .HDF (Amiberry 68020 + 8MB)": ("amiberry", "68020", False, "8192", "-s cpu_speed=max -s immediate_blits=true"),
    "THEA1200 v1.0.5 Hardware .HDF (FS-UAE 68020 + 8MB)": ("fsuae", "68020", False, "8192", "--amiga_model=A1200 --cpu=68020 --jit_compiler=0"),
    "A1200 Stock 14MHz Cycle-Exact .HDF (Amiberry)": ("amiberry", "68020", False, "8192", "-s cpu_speed=real -s cpu_cycle_exact=true -s blitter_cycle_exact=true"),
    "A1200 Blizzard 1230 68030 50MHz .HDF (Amiberry)": ("amiberry", "68030", False, "8192", "-s cpu_multiplier=4 -s immediate_blits=true"),
    "A1200 Turbo 68040 JIT + 16MB Z3 .HDF (Amiberry)": ("amiberry", "68040", True, "16384", "-s cpu_speed=max -s immediate_blits=true"),
    "A1200 Turbo 68030 JIT .HDF/.ZIP (FS-UAE)": ("fsuae", "68030", True, "8192", "--amiga_model=A1200"),
}
ARCH_RULES = "THEA1200 v1.0.5: Chip RAM 2MB | Fast RAM 8MB (<= 7.5MB) | 68020 AGA 640x480p | .hdf FFS (DOS\\1 + S/startup-sequence)"
