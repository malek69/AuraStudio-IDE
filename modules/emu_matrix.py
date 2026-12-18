import os, subprocess
from PySide6.QtWidgets import QWidget, QHBoxLayout, QComboBox, QPushButton, QLabel

EMUS = ["Amiberry (THEA1200)", "FS-UAE (A1200 040+JIT)", "FS-UAE (A1200 020)", "FS-UAE (A1200 060)", "RetroArch (PUAE)"]

class EmuMatrixPane(QWidget):
    def __init__(self, get_pdir_fn, run_cmd_fn, parent=None):
        super().__init__(parent)
        self.get_pdir, self.run_cmd = get_pdir_fn, run_cmd_fn
        lay = QHBoxLayout(self); lay.setContentsMargins(4, 2, 4, 2)
        lay.addWidget(QLabel("Emulator:"))
        self.prof_box = QComboBox(); self.prof_box.addItems(EMUS); lay.addWidget(self.prof_box, 1)
        btn = QPushButton("Uruchom w Emulatorze"); btn.clicked.connect(self.launch_selected_test); lay.addWidget(btn)

    def run_arch_audit(self): pass

    def _find_art(self, pdir, exts):
        c = [(os.path.getmtime(os.path.join(r, f)), os.path.join(r, f)) for r, _, fs in os.walk(pdir) if ".git" not in r for f in fs if f.lower().endswith(exts)]
        return sorted(c, reverse=True)[0][1] if c else None

    def launch_selected_test(self):
        pdir, emu = self.get_pdir(), self.prof_box.currentText()
        if "Amiberry" in emu:
            a = self._find_art(pdir, (".lha", ".zip", ".adf"))
            if a: self.run_cmd(f"flatpak run --filesystem=/run/media/malek69/EBF6-F1CB --filesystem={os.path.dirname(a)} com.blitterstudio.amiberry --autoload \"{a}\" -G")
        elif "RetroArch" in emu:
            a = self._find_art(pdir, (".lha", ".zip", ".adf"))
            if a: self.run_cmd(f"retroarch -L puae_libretro.so \"{a}\"")
        else:
            a = self._find_art(pdir, (".zip", ".lha"))
            if not a: return
            cpu = "68060" if "060" in emu else ("68020" if "020" in emu else "68040")
            jit = "1" if "JIT" in emu else "0"
            z3 = "--zorro_iii_memory=32768" if cpu == "68060" else ""
            ex = f"unzip -q \"{a}\" -d /tmp/aura_emu" if a.lower().endswith(".zip") else f"mkdir -p /tmp/aura_emu && (cd /tmp/aura_emu && lha x -q \"{a}\")"
            self.run_cmd(f"rm -rf /tmp/aura_emu && {ex} && fs-uae --amiga_model=A1200 --cpu={cpu} --jit_compiler={jit} --chip_memory=2048 --fast_memory=8192 {z3} --floppy_drive_0_sounds=0 --hard_drive_0=/tmp/aura_emu")
