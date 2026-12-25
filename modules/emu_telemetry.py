import os, re, subprocess

class EmuTelemetry:
    def parse_config(self, project_dir=None):
        return {}

    def collect_live(self, emu_matrix, console_pane, project_dir):
        em = emu_matrix
        name = em.prof_box.currentText() if hasattr(em, "prof_box") else "THEA1200"
        short = name.split("(")[0].strip()
        emu = getattr(em, "_cur_emu", "amiberry").upper()
        cpu = getattr(em, "_cur_cpu", "68020")
        jit = "ON" if (hasattr(em, "chk_jit") and em.chk_jit.isChecked()) else "OFF"
        fast_kb = int(em.ram_box.currentText() or 8192) if hasattr(em, "ram_box") else 8192
        mb = fast_kb // 1024
        mem = f"{mb} MB Fast (.HDF)" if mb == 8 else f"{mb} MB Z3 Fast"
        pkg = em.pkg_box.currentText().strip() if (hasattr(em, "pkg_box") and em.pkg_box.currentText()) else "BRAK PACZKI"

        proc_html = "<span style='color:#64748b;'>IDLE</span>"
        running = False
        try:
            out = subprocess.check_output(["ps", "-eo", "pid,pcpu,rss,comm"], text=True, timeout=0.3)
            for ln in out.splitlines():
                p = ln.split()
                if len(p) >= 4 and any(k in p[3].lower() for k in ("amiberry", "fs-uae", "retroarch")):
                    running = True
                    proc_html = f"<span style='color:#22c55e;font-weight:bold;'>RUN</span> ({p[3]} PID:{p[0]} | CPU:{p[1]}% | RAM:{int(p[2])//1024}MB)"
                    break
        except Exception:
            pass

        raw = ""
        if console_pane and hasattr(console_pane, "output"):
            raw = console_pane.output.toPlainText().split("\n$ ")[-1][-6000:]
        lines = raw.splitlines()[-80:]

        res_m = next((l for l in reversed(lines) if "RES ->" in l), "")
        beam_m = next((re.search(r"BEAMCON0\s*=\s*([0-9a-fA-F]+)", l) for l in reversed(lines) if "BEAMCON0" in l), None)
        beam_v = beam_m.group(1).upper() if beam_m else ""
        if beam_v == "0B88":
            res_str, lace, freq_str = "AGA 640x480p (32-bit C2P)", "NON-LACE", "60.00Hz / 31.44kHz"
        else:
            res_str = "HighRes 640px" if "RES -> 1" in res_m else ("LoRes 320px" if "RES -> 0" in res_m else "Auto")
        pal_m = next((l for l in reversed(lines) if "PAL mode" in l), "")
        if beam_v != "0B88":
            lace = "LACE 480i" if "lace" in pal_m.lower() else "NON-LACE"
            vhz = re.search(r"V=([0-9.]+Hz)", pal_m)
            hhz = re.search(r"H=([0-9.]+Hz)", pal_m)
            freq_str = f"{vhz.group(1)} / {hhz.group(1)}" if (vhz and hhz) else "50.00Hz / 15.6kHz"
        cop_m = next((re.search(r"COP=([0-9a-fA-F]+)", l) for l in reversed(lines) if "COP=" in l), None)
        cop_str = f"${cop_m.group(1).upper()}" if cop_m else "$00020000"
        beam_m = next((re.search(r"BEAMCON0\s*=\s*([0-9a-fA-F]+)", l) for l in reversed(lines) if "BEAMCON0" in l), None)
        beam_str = f"${beam_m.group(1).upper()}" if beam_m else "$0020"

        pc_m = next((re.search(r"PC=([0-9a-fA-F]+)", l) for l in reversed(lines) if "PC=" in l), None)
        pc_val = pc_m.group(1).upper() if pc_m else "00000000"
        pc_i = int(pc_val, 16) if re.fullmatch(r"[0-9A-F]+", pc_val) else 0
        region = "FAST RAM" if (0x200000 <= pc_i <= 0x9FFFFF or pc_i >= 0x40000000) else ("KICK ROM" if pc_i >= 0xF80000 else ("CHIP RAM" if pc_i > 0 else "---"))

        aud_cells = []
        for ch in range(4):
            al = next((l for l in reversed(lines) if f"AUD{ch}:" in l), "")
            pm = re.search(r"PER=(\d+)", al)
            per = int(pm.group(1)) if pm else 0
            hz = f"{3546895 // per}Hz" if per > 0 else "---"
            if "forced idle" in al:
                st = f"<span style='color:#f59e0b;'>RDY</span> {hz}"
            elif al:
                st = f"<span style='color:#22c55e;font-weight:bold;'>DMA</span> {hz}"
            else:
                st = "<span style='color:#475569;'>OFF</span>"
            aud_cells.append(f"<b>CH{ch}</b>[{st}]")

        err_l = next((l.strip() for l in reversed(lines) if any(w in l for w in ("Error during", "Slave is illegal", "Exception", "Abort"))), "")
        err_html = f"  |  <span style='color:#ef4444;font-weight:bold;'>ALERT: {err_l[:58]}</span>" if err_l else ""

        return (
            f"<div style='font-family:Monospace;font-size:11px;line-height:1.35;'>"
            f"<span style='color:#38bdf8;font-weight:bold;'>[HW]</span> <b>{short}</b> | {emu} | MC{cpu} (JIT:{jit}) | Chip:2M + {mem} | {proc_html}<br>"
            f"<span style='color:#a855f7;font-weight:bold;'>[AGA/LISA]</span> {res_str} ({lace}) | {freq_str} | COP:{cop_str} | BEAM:{beam_str} | <span style='color:#38bdf8;font-weight:bold;'>[CPU]</span> PC:${pc_val} ({region})<br>"
            f"<span style='color:#22c55e;font-weight:bold;'>[PAULA 8364]</span> " + " ".join(aud_cells) + f" | <span style='color:#94a3b8;'>{pkg}</span>{err_html}"
            f"</div>"
        )
