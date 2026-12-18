import os, json, shlex, shutil, zipfile, subprocess
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton, QTextEdit, QFrame)

PROFILES = {
    "THEA1200 Stock v1.0.0 (Amiberry 68040 JIT)": ("amiberry", "68040", True, "8192", "Amiberry WHDBoot | Chip 2MB + ExpMem 7.5MB | Stock v1.0.0"),
    "A1200 Baremetal 68020 (FS-UAE No-JIT)": ("fsuae", "68020", False, "4096", "FS-UAE A1200 | 68020 No-JIT | Chip 2MB + Fast 4MB"),
    "A1200 Turbo 68040 (FS-UAE JIT)": ("fsuae", "68040", True, "8192", "FS-UAE A1200 | 68040 JIT | Chip 2MB + Fast 8MB"),
    "A1200 Extreme 68060 (FS-UAE Z3)": ("fsuae", "68060", True, "8192", "FS-UAE A1200 | 68060 JIT | Chip 2MB + Z3 32MB"),
    "RetroArch PUAE (WHDLoad .lha)": ("retroarch", "68020", False, "8192", "RetroArch libretro-puae | WHDLoad .lha"),
}

ARCH_RULES = "THEA1200 / A1200: Chip RAM 2MB | ExpMem <= 7.5MB | .slave bez HUNK_RELOC32 i movec | .lha bez S/startup-sequence"

class EmuMatrixPane(QWidget):
    def __init__(self, get_pdir_fn, run_cmd_fn, parent=None):
        super().__init__(parent)
        self.get_pdir, self.run_cmd = get_pdir_fn, run_cmd_fn
        lay = QVBoxLayout(self); lay.setContentsMargins(6, 6, 6, 6); lay.setSpacing(6)
        cards = QHBoxLayout(); cards.setSpacing(6); self.badges = {}
        for key, title in [("art", "PACZKA"), ("mem", "EXPMEM <=7.5M"), ("slave", ".SLAVE HUNK"), ("whd", "WHDBOOT")]:
            lbl = QLabel(f"{title}\n—"); lbl.setAlignment(Qt.AlignCenter)
            lbl.setStyleSheet("background:#0f172a;color:#94a3b8;border:1px solid #1e293b;border-radius:6px;padding:6px;font-weight:bold;font-size:11px;")
            self.badges[key] = lbl; cards.addWidget(lbl, 1)
        lay.addLayout(cards)
        row = QHBoxLayout(); row.addWidget(QLabel("Emulator:"))
        self.prof_box = QComboBox(); self.prof_box.addItems(list(self.get_all_profiles().keys()))
        self.prof_box.currentTextChanged.connect(self._on_prof)
        row.addWidget(self.prof_box, 1)
        b1 = QPushButton("Audyt THEA1200"); b1.clicked.connect(self.run_arch_audit)
        b2 = QPushButton("Uruchom Emulator"); b2.clicked.connect(self.launch_selected_test)
        row.addWidget(b1); row.addWidget(b2); lay.addLayout(row)
        self.info_box = QTextEdit(); self.info_box.setReadOnly(True)
        self.info_box.setStyleSheet("background:#060b19;color:#cbd5e1;border:1px solid #1e293b;font-family:Monospace;font-size:12px;padding:8px;border-radius:6px;")
        lay.addWidget(self.info_box, 1); self._on_prof(self.prof_box.currentText())
    def _set_badge(self, key, title, val, st="ok"):
        cols = {"ok": ("#052e16", "#4ade80", "#166534"), "warn": ("#422006", "#facc15", "#854d0e"), "err": ("#450a0a", "#f87171", "#991b1b"), "idle": ("#0f172a", "#94a3b8", "#1e293b")}
        bg, fg, bd = cols.get(st, cols["idle"])
        self.badges[key].setText(f"{title}\n{val}")
        self.badges[key].setStyleSheet(f"background:{bg};color:{fg};border:1px solid {bd};border-radius:6px;padding:6px;font-weight:bold;font-size:11px;")

    def _cfg(self, key, default):
        fp = os.path.expanduser("~/.aurastudio/config.json")
        if os.path.isfile(fp):
            try: return json.load(open(fp, encoding="utf-8")).get(key) or default
            except Exception: pass
        return default

    def get_all_profiles(self):
        out = dict(PROFILES)
        for name, item in self._cfg("custom_emus", {}).items():
            out[name] = ("custom", item.get("cpu", "68040"), item.get("jit", True), item.get("fast", "8192"), item.get("cmd", ""))
        return out

    def _on_prof(self, name):
        p = self.get_all_profiles().get(name)
        if p: self.info_box.setPlainText(f"[PROFIL] {p[4]}\n\n{ARCH_RULES}")

    def _find_artifact(self, pdir, want_lha=True):
        if not pdir or not os.path.isdir(pdir): return None
        exts = (".lha",) if want_lha else (".zip", ".lha"); cands = []
        for r, _, fs in os.walk(pdir):
            if ".git" in r: continue
            for f in fs:
                if f.lower().endswith(exts):
                    fp = os.path.join(r, f); cands.append((os.path.getmtime(fp), fp))
        cands.sort(reverse=True); return cands[0][1] if cands else None
    def run_arch_audit(self):
        pdir = self.get_pdir(); art = self._find_artifact(pdir, True) or self._find_artifact(pdir, False)
        if not art:
            for k, t in [("art", "PACZKA"), ("mem", "EXPMEM <=7.5M"), ("slave", ".SLAVE HUNK"), ("whd", "WHDBOOT")]: self._set_badge(k, t, "BRAK", "idle")
            self.info_box.setPlainText(f"Brak paczki .lha/.zip w {pdir}\n\n{ARCH_RULES}"); return
        sz = os.path.getsize(art) / (1048576); warns = []; unp = sz; slaves = []; has_ss1 = False
        self._set_badge("art", "PACZKA", f"{os.path.basename(art)} ({sz:.1f}M)", "ok")
        if art.lower().endswith(".lha"):
            tmp = "/tmp/aura_audit_lha"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp, exist_ok=True)
            subprocess.run(["lha", "x", "-q", art], cwd=tmp, check=False); tb = 0
            for r, _, fs in os.walk(tmp):
                for f in fs:
                    fp = os.path.join(r, f); tb += os.path.getsize(fp); rel = os.path.relpath(fp, tmp).lower()
                    if rel == "s/startup-sequence": has_ss1 = True
                    if rel.endswith(".slave"): slaves.append(fp)
            unp = tb / 1048576
            if has_ss1: warns.append("BLAD WHDLoad: Paczka zawiera S/startup-sequence!")
            if not slaves: warns.append("BLAD WHDLoad: Brak pliku .slave!")
            sl_ok = bool(slaves)
            for sl in slaves:
                d = open(sl, "rb").read()
                if b"\x00\x00\x03\xec" in d: warns.append(f"BLAD: {os.path.basename(sl)} zawiera HUNK_RELOC32!"); sl_ok = False
                if b"\x4e\x7a" in d or b"\x4e\x7b" in d: warns.append(f"UWAGA: {os.path.basename(sl)} zawiera movec!"); sl_ok = False
            shutil.rmtree(tmp, ignore_errors=True)
            self._set_badge("slave", ".SLAVE HUNK", "CZYSTY" if sl_ok else "BLAD", "ok" if sl_ok else "err")
            self._set_badge("whd", "WHDBOOT", "BRAK SS1" if not has_ss1 else "MA SS1!", "ok" if not has_ss1 else "err")
        else:
            self._set_badge("slave", ".SLAVE HUNK", "TRYB ZIP", "idle"); self._set_badge("whd", "WHDBOOT", "TRYB ZIP", "idle")
        if unp > 7.5: warns.append(f"BLAD: Rozmiar {unp:.2f} MB > 7.5 MB ExpMem!"); self._set_badge("mem", "EXPMEM <=7.5M", f"{unp:.2f} MB!", "err")
        elif unp > 6.8: warns.append(f"UWAGA: Rozmiar {unp:.2f} MB blisko 7.5 MB!"); self._set_badge("mem", "EXPMEM <=7.5M", f"{unp:.2f} MB", "warn")
        else: self._set_badge("mem", "EXPMEM <=7.5M", f"{unp:.2f} MB OK", "ok")
        st = "OK - 100% zgodne z THEA1200 / A1200!" if not warns else "\n".join(warns)
        self.info_box.setPlainText(f"Audyt: {os.path.basename(art)} ({sz:.2f} MB -> {unp:.2f} MB rozp.)\nWynik: {st}\n\n{ARCH_RULES}")

    def launch_selected_test(self):
        pdir = self.get_pdir(); emu, cpu, jit_b, fast, extra = self.get_all_profiles()[self.prof_box.currentText()]
        art = self._find_artifact(pdir, emu in ("amiberry", "retroarch"))
        if not art: self.info_box.setPlainText("Brak pliku .lha/.zip do uruchomienia."); return
        q = shlex.quote(art)
        if emu == "custom": self.run_cmd(extra.replace("{art}", q))
        elif emu == "amiberry":
            usb = self._cfg("usb_mount_base", f"/run/media/{os.environ.get('USER', 'user')}")
            fs = f"--filesystem={usb}" if os.path.isdir(usb) else f"--filesystem={os.path.dirname(art)}"
            c = self._cfg("cmd_amiberry", "amiberry" if shutil.which("amiberry") else f"flatpak run {fs} com.blitterstudio.amiberry")
            self.run_cmd(f"{c} --autoload {q} -G")
        elif emu == "retroarch": self.run_cmd(f"{self._cfg('cmd_retroarch', 'retroarch')} -L puae_libretro.so {q}")
        else:
            jit = "1" if jit_b else "0"; z3 = "--zorro_iii_memory=32768" if cpu == "68060" else ""; c = self._cfg("cmd_fsuae", "fs-uae")
            ext_cmd = f"unzip -q {q} -d /tmp/aura_test_emu" if art.lower().endswith(".zip") else f"mkdir -p /tmp/aura_test_emu && (cd /tmp/aura_test_emu && lha x -q {q})"
            self.run_cmd(f"rm -rf /tmp/aura_test_emu && {ext_cmd} && {c} --amiga_model=A1200 --cpu={cpu} --jit_compiler={jit} --chip_memory=2048 --fast_memory={fast} {z3} --floppy_drive_0_sounds=0 --hard_drive_0=/tmp/aura_test_emu")
