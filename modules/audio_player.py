import os, subprocess
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget, QSpinBox, QMessageBox)

class AmigaAudioManager:
    EXTS = (".adp", ".wav", ".ogg", ".mod", ".rawb", ".8svx")
    def __init__(self): self._proc = None

    def stop(self):
        if self._proc and self._proc.poll() is None:
            self._proc.terminate()
        self._proc = None

    def scan_audio(self, project_dir):
        if not project_dir or not os.path.exists(project_dir): return []
        found = []
        for root, _, files in os.walk(project_dir):
            if ".git" in root or "archive_proto" in root: continue
            for f in files:
                if f.lower().endswith(self.EXTS):
                    full = os.path.join(root, f)
                    found.append({"name": f, "path": os.path.relpath(full, project_dir), "full": full, "kb": os.path.getsize(full) / 1024})
        return sorted(found, key=lambda x: x["path"])

    def play_sample(self, full_path):
        self.stop()
        if not os.path.exists(full_path): return False, "Brak pliku audio"
        low = full_path.lower()
        if low.endswith((".wav", ".ogg")):
            self._proc = subprocess.Popen(["pw-play", full_path])
        elif low.endswith(".rawb"):
            self._proc = subprocess.Popen(["ffplay", "-nodisp", "-autoexit", "-f", "s8", "-ar", "28000", "-ac", "1", full_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            self._proc = subprocess.Popen(["ffplay", "-nodisp", "-autoexit", full_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True, f"Odtwarzanie: {os.path.basename(full_path)}"

class WorkshopPane(QWidget):
    def __init__(self, get_pdir_fn, launch_wb_fn, audio_mgr=None, parent=None):
        super().__init__(parent)
        self.get_pdir, self.launch_wb = get_pdir_fn, launch_wb_fn
        self.audio = audio_mgr or AmigaAudioManager()
        lay = QVBoxLayout(self); lay.setContentsMargins(6, 6, 6, 6); lay.setSpacing(6)
        top = QHBoxLayout()
        b_wb = QPushButton("Otwórz Warsztat Statków 3D (Port 8766)"); b_wb.clicked.connect(self.launch_wb)
        b_rf = QPushButton("Odśwież Audio"); b_rf.clicked.connect(self.reload)
        top.addWidget(b_wb, 1); top.addWidget(b_rf); lay.addLayout(top)
        paula = QHBoxLayout()
        self.chip_lbl = QLabel("Chip RAM Audio: 0 KB / 2048 KB"); self.chip_lbl.setStyleSheet("color:#38bdf8;font-weight:bold;font-size:12px;")
        self.vol_spin = QSpinBox(); self.vol_spin.setRange(22, 28); self.vol_spin.setValue(26)
        self.vol_lbl = QLabel("Paula DMA: #26 ($001a)"); self.vol_lbl.setStyleSheet("color:#4ade80;font-weight:bold;font-size:12px;")
        self.vol_spin.valueChanged.connect(lambda v: self.vol_lbl.setText(f"Paula DMA: #{v} ($00{v:02x})"))
        paula.addWidget(self.chip_lbl, 1); paula.addWidget(QLabel("Głośność (22-28):")); paula.addWidget(self.vol_spin); paula.addWidget(self.vol_lbl); lay.addLayout(paula)
        self.lst = QListWidget(); self.lst.setStyleSheet("background:#060b19;color:#e2e8f0;border:1px solid #1e293b;border-radius:6px;font-family:Monospace;font-size:12px;")
        self.lst.itemDoubleClicked.connect(self.play_selected); lay.addWidget(self.lst, 1)
        act = QHBoxLayout()
        b_pl = QPushButton("Odtwórz"); b_pl.clicked.connect(self.play_selected)
        b_st = QPushButton("Stop"); b_st.clicked.connect(self.audio.stop)
        b_cv = QPushButton("Konwertuj -> Paula 28kHz (.rawb)"); b_cv.clicked.connect(self.convert_to_paula)
        act.addWidget(b_pl); act.addWidget(b_st); act.addWidget(b_cv, 1); lay.addLayout(act)
    def reload(self):
        self.lst.clear(); pdir = self.get_pdir()
        items = self.audio.scan_audio(pdir); tot_kb = sum(x["kb"] for x in items)
        self.chip_lbl.setText(f"Chip RAM Audio: {tot_kb:.1f} KB / 2048 KB ({len(items)} plików)")
        for x in items:
            from PySide6.QtWidgets import QListWidgetItem
            it = QListWidgetItem(f"{x['path']}  [{x['kb']:.1f} KB]"); it.setData(Qt.UserRole, x["full"]); self.lst.addItem(it)

    def play_selected(self):
        it = self.lst.currentItem()
        if it: self.audio.play_sample(it.data(Qt.UserRole))

    def convert_to_paula(self):
        it = self.lst.currentItem()
        if not it: return
        src = it.data(Qt.UserRole); out = os.path.splitext(src)[0] + "_paula28k.rawb"
        subprocess.run(["ffmpeg", "-y", "-i", src, "-ar", "28000", "-ac", "1", "-f", "s8", out], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.reload(); QMessageBox.information(self, "Paula Audio", f"Zapisano 8-bit 28kHz PCM:\n{os.path.basename(out)}")
