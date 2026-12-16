import os

class EmuTelemetry:
    def parse_config(self, cfg_path):
        info = {
"processor": "MC68020/040", "jit": "OFF", "chip_ram": "2 MB", "fast_ram": "8 MB", "chipset": "AGA", "kickstart": "3.1"}
        if not cfg_path or not os.path.exists(cfg_path):
            return info
        with open(cfg_path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                l = line.strip().lower()
                if "=" not in l:
                    continue
                k, v = [x.strip() for x in l.split("=", 1)]
                if k in ("amiga_model", "cpu_type"):
                    info["processor"] = v.upper()
                elif k in ("jit_compiler", "cachesize"):
                    info["jit"] = "ON" if v not in ("0", "false", "none") else "OFF"
                elif k in ("chip_memory", "chipmem_size"):
                    info["chip_ram"] = v.upper()
                elif k in ("fast_memory", "z3mem_size", "fastmem_size"):
                    info["fast_ram"] = v.upper()
                elif k in ("kickstart_file", "kickstart_rom"):
                    info["kickstart"] = os.path.basename(v)
        return info
