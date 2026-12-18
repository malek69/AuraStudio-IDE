import os, subprocess
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget, QListWidgetItem, QSpinBox, QButtonGroup, QMessageBox)

class AmigaAudioManager:
    EXTS = (".adp", ".wav", ".ogg", ".mod", ".rawb", ".8svx")
    def __init__(self): self._proc = None
    def stop(self):
        if self._proc and self._proc.poll() is None: self._proc.terminate()
        self._proc = None
    def scan_audio(self, pdir):
        if not pdir or not os.path.exists(pdir): return []
        out = []
        for r, _, fs in os.walk(pdir):
            if ".git" in r or "archive_proto" in r: continue
            for f in fs:
                if f.lower().endswith(self.EXTS):
                    fp = os.path.join(r, f); out.append({"name": f, "path": os.path.relpath(fp, pdir), "full": fp, "kb": os.path.getsize(fp) / 1024})
        return sorted(out, key=lambda x: x["path"])
    def play_sample(self, fp):
        self.stop()
        if not os.path.exists(fp): return False, "Brak pliku"
        low = fp.lower()
        if low.endswith((".wav", ".ogg")): self._proc = subprocess.Popen(["pw-play", fp])
        elif low.endswith(".rawb"): self._proc = subprocess.Popen(["ffplay", "-nodisp", "-autoexit", "-f", "s8", "-ar", "28000", "-ac", "1", fp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else: self._proc = subprocess.Popen(["ffplay", "-nodisp", "-autoexit", fp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True, f"Odtwarzanie: {os.path.basename(fp)}"

class WorkshopPane(QWidget):
    def __init__(self, get_pdir_fn, launch_wb_fn, audio_mgr=None, parent=None):
        super().__init__(parent)
        self.get_pdir, self.launch_wb = get_pdir_fn, launch_wb_fn
        self.audio = audio_mgr or AmigaAudioManager()
        self._cat = "AUDIO"
        lay = QVBoxLayout(self); lay.setContentsMargins(6, 6, 6, 6); lay.setSpacing(6)
        top = QHBoxLayout()
        self.b_wb = QPushButton("Otwórz Warsztat 3D (Port 8766)"); self.b_wb.clicked.connect(self._open_wb)
        b_rf = QPushButton("Odśwież Zasoby"); b_rf.clicked.connect(self.reload)
        top.addWidget(self.b_wb, 1); top.addWidget(b_rf); lay.addLayout(top)
        cats = QHBoxLayout(); self.grp = QButtonGroup(self)
        for cid, clbl in [("AUDIO", "Audio Paula"), ("3D", "Modele 3D / AGA"), ("TOOLS", "Skrypty tools/")]:
            b = QPushButton(clbl); b.setCheckable(True); b.setChecked(cid == "AUDIO")
            b.clicked.connect(lambda _, x=cid: self._set_cat(x)); self.grp.addButton(b); cats.addWidget(b)
        lay.addLayout(cats)
        paula = QHBoxLayout()
        self.chip_lbl = QLabel("Chip RAM: 0 KB / 2048 KB"); self.chip_lbl.setStyleSheet("color:#38bdf8;font-weight:bold;font-size:12px;")
        self.vol_spin = QSpinBox(); self.vol_spin.setRange(22, 28); self.vol_spin.setValue(26)
        self.vol_lbl = QLabel("Paula DMA: #26 ($001a)"); self.vol_lbl.setStyleSheet("color:#4ade80;font-weight:bold;font-size:12px;")
        self.vol_spin.valueChanged.connect(lambda v: self.vol_lbl.setText(f"Paula DMA: #{v} ($00{v:02x})"))
        paula.addWidget(self.chip_lbl, 1); paula.addWidget(QLabel("Głośność (22-28):")); paula.addWidget(self.vol_spin); paula.addWidget(self.vol_lbl); lay.addLayout(paula)
        self.lst = QListWidget(); self.lst.setStyleSheet("background:#060b19;color:#e2e8f0;border:1px solid #1e293b;border-radius:6px;font-family:Monospace;font-size:12px;")
        self.lst.itemDoubleClicked.connect(self.run_selected); lay.addWidget(self.lst, 1)
        act = QHBoxLayout()
        self.b_run = QPushButton("Odtwórz / Uruchom"); self.b_run.clicked.connect(self.run_selected)
        b_st = QPushButton("Stop Audio"); b_st.clicked.connect(self.audio.stop)
        self.b_cv = QPushButton("Konwertuj -> Paula 28kHz (.rawb)"); self.b_cv.clicked.connect(self.convert_to_paula)
        act.addWidget(self.b_run); act.addWidget(b_st); act.addWidget(self.b_cv, 1); lay.addLayout(act)
    def _set_cat(self, c):
        self._cat = c; self.reload()

    def _open_wb(self):
        pdir = self.get_pdir()
        if pdir and os.path.isfile(os.path.join(pdir, "start_workbench.sh")):
            subprocess.Popen(["bash", os.path.join(pdir, "start_workbench.sh")], cwd=pdir)
        elif callable(self.launch_wb): self.launch_wb()

    def reload(self):
        self.lst.clear(); pdir = self.get_pdir()
        if not pdir or not os.path.isdir(pdir): return
        is_ide = os.path.basename(pdir) == "AuraStudio-IDE"
        if is_ide and self._cat == "AUDIO": self._cat = "TOOLS"
        self.b_cv.setVisible(self._cat == "AUDIO")
        if self._cat == "AUDIO":
            items = self.audio.scan_audio(pdir); tot = sum(x["kb"] for x in items)
            self.chip_lbl.setText(f"Chip RAM Audio: {tot:.1f} KB / 2048 KB ({len(items)} plików)")
            for x in items:
                it = QListWidgetItem(f"{x['path']}  [{x['kb']:.1f} KB]"); it.setData(Qt.UserRole, x["full"]); self.lst.addItem(it)
        elif self._cat == "3D":
            exts = (".msh", ".pof", ".obj", ".vec", ".iff", ".ilbm", ".png", ".dds", ".json") if is_ide else (".msh", ".pof", ".obj", ".vec", ".iff", ".ilbm", ".png", ".dds")
            cnt = 0; kb = 0.0
            for r, _, fs in os.walk(pdir):
                if ".git" in r: continue
                for f in sorted(fs):
                    if f.lower().endswith(exts):
                        fp = os.path.join(r, f); s = os.path.getsize(fp) / 1024; cnt += 1; kb += s
                        it = QListWidgetItem(f"{os.path.relpath(fp, pdir)}  [{s:.1f} KB]"); it.setData(Qt.UserRole, fp); self.lst.addItem(it)
            self.chip_lbl.setText(f"Zasoby 3D/GFX: {kb:.1f} KB ({cnt} plików)")
        else:
            tdir = os.path.join(pdir, "tools"); cnt = 0
            for fn in sorted(os.listdir(tdir)) if os.path.isdir(tdir) else []:
                if fn.endswith((".py", ".sh")):
                    fp = os.path.join(tdir, fn); cnt += 1
                    it = QListWidgetItem(f"tools/{fn}"); it.setData(Qt.UserRole, fp); self.lst.addItem(it)
            self.chip_lbl.setText(f"Narzędzia projektowe: {cnt} skryptów w tools/")

    def run_selected(self):
        it = self.lst.currentItem()
        if not it: return
        fp = it.data(Qt.UserRole)
        if self._cat == "AUDIO": self.audio.play_sample(fp)
        elif self._cat == "TOOLS":
            cmd = ["python3", fp] if fp.endswith(".py") else ["bash", fp]
            res = subprocess.run(cmd, cwd=self.get_pdir(), capture_output=True, text=True)
            QMessageBox.information(self, os.path.basename(fp), (res.stdout or res.stderr or "Wykonano OK")[-1200:])

    def convert_to_paula(self):
        it = self.lst.currentItem()
        if not it or self._cat != "AUDIO": return
        src = it.data(Qt.UserRole); out = os.path.splitext(src)[0] + "_paula28k.rawb"
        subprocess.run(["ffmpeg", "-y", "-i", src, "-ar", "28000", "-ac", "1", "-f", "s8", out], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.reload(); QMessageBox.information(self, "Paula Audio", f"Zapisano 8-bit 28kHz PCM:\n{os.path.basename(out)}")
