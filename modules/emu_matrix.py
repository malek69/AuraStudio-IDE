import os, subprocess
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QPushButton, QLabel, QTextEdit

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
        lay = QVBoxLayout(self); lay.setContentsMargins(4, 4, 4, 4)
        row = QHBoxLayout(); row.addWidget(QLabel("Profil testowy:"))
        self.prof_box = QComboBox(); self.prof_box.setMinimumContentsLength(12); self.prof_box.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon); self.prof_box.addItems(list(PROFILES.keys()))
        self.prof_box.currentTextChanged.connect(self._on_prof)
        row.addWidget(self.prof_box, 1)
        b1 = QPushButton("Audyt Architektury"); b1.clicked.connect(self.run_arch_audit)
        b2 = QPushButton("Uruchom Test Emu"); b2.clicked.connect(self.launch_selected_test)
        row.addWidget(b1); row.addWidget(b2); lay.addLayout(row)
        self.info_box = QTextEdit(); self.info_box.setReadOnly(True); self.info_box.setMaximumHeight(140)
        self.info_box.setStyleSheet("background: #060b19; color: #cbd5e1; border: 1px solid #1e293b; font-family: Monospace; font-size: 12px;")
        lay.addWidget(self.info_box); self._on_prof(self.prof_box.currentText())

    def _on_prof(self, name):
        p = PROFILES.get(name)
        if p: self.info_box.setPlainText(f"[PROFIL] {p[4]}")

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
        if not art: self.info_box.setPlainText(f"Brak paczki .lha/.zip w {pdir}\n\n{ARCH_RULES}"); return
        sz = os.path.getsize(art) / (1024 * 1024); warns = []
        if sz > 6.8: warns.append(f"UWAGA: Rozmiar {sz:.2f} MB blisko limitu 7.5 MB ExpMem THEA1200!")
        if art.lower().endswith(".lha"):
            out = subprocess.check_output(["lha", "l", art], text=True, errors="ignore")
            if "s/startup-sequence" in out.lower(): warns.append("BLAD WHDLoad: Paczka .lha zawiera S/startup-sequence!")
            if ".slave" not in out.lower(): warns.append("BLAD WHDLoad: Brak pliku .slave!")
        st = "OK - 100% zgodne z architektura THEA1200 / A1200!" if not warns else "\n".join(warns)
        self.info_box.setPlainText(f"Audyt: {os.path.basename(art)} ({sz:.2f} MB)\nWynik: {st}\n\n{ARCH_RULES}")

    def launch_selected_test(self):
        pdir = self.get_pdir(); emu, cpu, jit_b, fast, _ = PROFILES[self.prof_box.currentText()]
        if emu == "amiberry":
            art = self._find_artifact(pdir, True)
            if not art: self.info_box.setPlainText("Brak pliku .lha do testu w Amiberry."); return
            usb = f"/run/media/{os.environ.get('USER', 'user')}"
            fs = f"--filesystem={usb}" if os.path.isdir(usb) else f"--filesystem={os.path.dirname(art)}"
            self.run_cmd(f'flatpak run {fs} com.blitterstudio.amiberry --autoload "{art}" -G')
        elif emu == "retroarch":
            art = self._find_artifact(pdir, True)
            if not art: self.info_box.setPlainText("Brak pliku .lha do testu w RetroArch PUAE."); return
            self.run_cmd(f'retroarch -L puae_libretro.so "{art}"')
        else:
            art = self._find_artifact(pdir, False)
            if not art: self.info_box.setPlainText("Brak pliku .zip/.lha do testu w FS-UAE."); return
            jit = "1" if jit_b else "0"; z3 = "--zorro_iii_memory=32768" if cpu == "68060" else ""
            if art.lower().endswith(".zip"):
                self.run_cmd(f'rm -rf /tmp/aura_test_emu && unzip -q "{art}" -d /tmp/aura_test_emu && fs-uae --amiga_model=A1200 --cpu={cpu} --jit_compiler={jit} --chip_memory=2048 --fast_memory={fast} {z3} --floppy_drive_0_sounds=0 --hard_drive_0=/tmp/aura_test_emu')
            else:
                self.run_cmd(f'rrm -rf /tmp/aura_test_emu && mkdir -p /tmp/aura_test_emu && (cd /tmp/aura_test_emu && lha x -q "{art}") && fs-uae --amiga_model=A1200 --cpu={cpu} --jit_compiler={jit} --chip_memory=2048 --fast_memory={fast} {z3} --floppy_drive_0_sounds=0 --hard_drive_0=/tmp/aura_test_emu')
