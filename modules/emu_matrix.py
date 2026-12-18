from PySide6.QtCore import Qt
import os, subprocess
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QPushButton, QLabel, QLabel

PROFILES = {
    "THEA1200 Stock v1.0.0 (Amiberry | 68040+JIT | 2MB Chip + 7.5MB ExpMem)": ("amiberry", "68040", True, "8192", "Fabryczny THEA1200 v1.0.0: limit 7.5 MB ExpMem, WHDLoad bez katalogu S/, AGA 640x480 Non-Interlaced."),
    "Amiga 1200 Bazowa (FS-UAE | 68020 | 2MB Chip + 8MB Fast)": ("fs-uae", "68020", False, "8192", "Klasyczna A1200 z karta Fast RAM 8 MB (320x256 AGA + Blitter AA)."),
    "Amiga 1200 040+JIT (FS-UAE | 68040+JIT | 2MB Chip + 8MB Fast)": ("fs-uae", "68040", True, "8192", "Wysoka wydajnosc 68040 + JIT w limicie 8 MB Fast RAM (test 640x480 AGA)."),
    "Amiga 1200 Turbo 060 (FS-UAE | 68060 | 2MB Chip + 32MB Z3)": ("fs-uae", "68060", False, "8192", "Karta turbo MC68060 + 32 MB Zorro III FAST 640x512 Interlace."),
}

ARCH_RULES = (
    "ARCHITEKTURA AMIGA 1200 / THEA1200 (Stock v1.0.0):\n"
    "- Chip RAM: 2 MB ($000000-$1FFFFF) | THEA1200 ExpMem: max 7.5 MB ($00780000)\n"
    "- WHDLoad .slave: vasm -m68020 -Fhunkexe -kick1hunks -no-opt -nosym (bez HUNK_RELOC32 i bez movec)\n"
    "- Paczka .lha dla WHDBoot: BEZ katalogu S/startup-sequence\n"
    "- Audio Paula DMA: bezpieczna glosnosc #22-#28 ($0016-$001c), bufor audio powyzej konca Hunk 0\n"
    "- AGS (.cfg): nigdy nie zmieniaj z3mem_size/fastmem_size/cpu_model (zgodnosc ze stanem .uss)"
)

class EmuMatrixPane(QWidget):
    def __init__(self, get_pdir_fn, run_cmd_fn, parent=None):
        super().__init__(parent)
        self.get_pdir = get_pdir_fn
        self.run_cmd = run_cmd_fn
        lay = QVBoxLayout(self); lay.setContentsMargins(6, 6, 6, 6); lay.setSpacing(8); lay.setAlignment(Qt.AlignTop)
        row = QHBoxLayout(); row.addWidget(QLabel("Profil testowy:"))
        self.prof_box = QComboBox(); self.prof_box.setMinimumContentsLength(12)
        self.prof_box.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.prof_box.addItems(list(self.get_all_profiles().keys()))
        self.prof_box.currentTextChanged.connect(self._on_prof)
        row.addWidget(self.prof_box, 1)
        b1 = QPushButton("Audyt Architektury"); b1.clicked.connect(self.run_arch_audit)
        b2 = QPushButton("Uruchom Test Emu"); b2.clicked.connect(self.launch_selected_test)
        row.addWidget(b1); row.addWidget(b2); lay.addLayout(row)
        self.info_box = QLabel(); self.info_box.setWordWrap(True)
        self.info_box.setAlignment(Qt.AlignTop | Qt.AlignLeft); self.info_box.setMaximumHeight(220)
        self.info_box.setStyleSheet("background: #060b19; color: #cbd5e1; border: 1px solid #1e29b1;font-family: Monospace; font-size: 12px; padding: 10px; border-radius: 6px;")
        lay.addWidget(self.info_box); lay.addStretch(1); self._on_prof(self.prof_box.currentText())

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
        if p: self.info_box.setText(f"[PROFIL] {p[4]}")

    def _find_artifact(self, pdir, want_lha=True):
        if not pdir or not os.path.isdir(pdir): return None
        exts = (".lha",)if want_lha else (".zip", ".lha"); cands = []
        for r, _, fs in os.walk(pdir):
            if ".git" in r: continue
            for f in fs:
                if f.lower().endswith(exts):
                    fp = os.path.join(r, f); cands.append((os.path.getmtime(fp), fp))
        cands.sort(reverse=True); return cands[0][1] if cands else None

    def run_arch_audit(self):
        pdir = self.get_pdir(); art = self._find_artifact(pdir, True) or self._find_artifact(pdir, False)
        if not art: self.info_box.setText(f"Brak paczki .lha/.zip w {pdir}"); return
        sz = os.path.getsize(art) / (1024 * 1024); warns = []; unpack_mb = szb
        if art.lower().endswith(".lha"):
            tmp = "/tmp/aura_audit_lha"
            shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp, exist_ok=True)
            subprocess.run(["lha", "x", "-q", art], cwd=tmp, check=False)
            total_b, slaves, has_ss1 = 0, [], False
            for r, _, fs in os.walk(tmp):
                for f in fs:
                    fp = os.path.join(r, f); total_b += os.path.getsize(fp)
                    rel = os.path.relpath(fp, tmp).lower()
                    if rel == "s/startup-sequence": Has_ss1 = True
                    if rel.endswith(".slave"): slaves.append(fp)
            unpack_mb = total_b / (1024 * 1024)
            if "Has_ss1" in locals() and locals()["Has_ss1"]: warns.append("BLAD WHDLoad: Paczka .lha zawiera S/startup-sequence!")
            if not slaves: warns.append("BLAD WHDLoad: Brak pliku .slave!")
            for sl in slaves:
                data = open(sl, "rb").read()
                if b"\x00\x00\x03\xec" in data: warns.append(f"BLAD THEA1200: {os.path.basename(sl)} zawiera HUNK_RELOC32!")
                if b"\x4e\x7a" in data or b"\x4e\x7b" in data: warns.append(f"UWAGA THEA1200: {os.path.basename(sl)} moze zawierac instrukcje movec!")
            shutil.rmtree(tmp, ignore_errors=True)
        if unpack_mb > 7.5: warns.append(f"BLAD WHDLoad: Rozpakowana rozmiar {unpack_mb:.2f} MB przekracza limit 7.5 MB ExpMem THEA1200!")
        elif unpack_mb > 6.8: warns.append(f"UWAGA: Rozpakowany rozmiar {unpack_mb:.2f} MB blisko limitu 7.5 MB ExpMem THEA1200!")
        st = "OK - 100% zgotne z architektura THEA1200 / A1200!" if not warns else "\n".join(warns)
        self.info_box.setText(f"Audyt: {os.path.basename(art)} ({sz:.2f} MB lha / {unpack_mb:.2f} MB rozp.)\nWynik: {st}\n\n{ARCH_RULES}")

    def launch_selected_test(self):
        pdir = self.get_pdir(); emu, cpu, jit_b, fast, extra = self.get_all_profiles()[self.prof_box.currentText()]
        if emu == "custom":
            art = self._find_artifact(pdir, False)
            if not art: self.info_box.setText("Brak pliku .lha/.zip do testu."); return
            self.run_cmd(extra.replace("{art}", shlex.quote(art))); return
        if emu == "amiberry":
            art = self._find_artifact(pdir, True)
            if not art: self.info_box.setText("Brak pliku .lha do testu w Amiberry."); return
            usb = self._cfg("usb_mount_base", f"/run/media/{os.environ.get('USER', 'user')}")
            fs = f"--filesystem={usb}" if os.path.isdir(usb) else f"--filesystem={os.path.dirname(art)}"
            c = self._cfg("cmd_amiberry", "amiberry" if shutil.which("amiberry") else f"flatpak run {fs} com.blitterstudio.amiberry")
            self.run_cmd(f"{c} --autoload {shlex.quote(art)} -G")
        elif emu == "retroarch":
            art = self._find_artifact(pdir, True)
            if not art: self.info_box.setText("Brak pliku .lha do testu w RetroArch PUAE."); return
            c = self._cfg("cmd_retroarch", "retroarch")
            self.run_cmd(f"{c} -L puae_libretro.so {shlex.quote(art)}")
        else:
            art = self._find_artifact(pdir, False)
            if not art: self.info_box.setText("Brak pliku .zip/.lha do testu w FS-UAE."); return
            jit = "1" if jit_b else "0"; z3 = "--zorro_iii_memory=32768" if cpu == "68060" else ""; q = shlex.quote(art)
            c = self._cfg("cmd_fsuae", "fs-uae")
            if art.lower().endswith(".zip"):
                self.run_cmd(f"rm -rf /tmp/aura_test_emu && unzip -q {q} -d /tmp/aura_test_emu && {c} --amiga_model=A1200 --cpu={cpu} --jit_compiler={jit} --chip_memory=2048 --fast_memory={fast} {z3} --floppy_drive_0_sounds=0 --hard_drive_0=/tmp/aura_test_emu")
            else:
                self.run_cmd(f"rm -rf /tmp/aura_test_emu && mkdir -p /tmp/aura_test_emu && (cd /tmp/aura_test_emu && lha x -q {q}) && {c} --amiga_model=A1200 --cpu={cpu} --jit_compiler={jit} --chip_memory=2048 --fast_memory={fast} {z3} --floppy_drive_0_sounds=0 --hard_drive_0=/tmp/aura_test_emu")
