import os
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QListWidget, QLineEdit, QPushButton, QSpinBox, QCheckBox, QTextEdit, QMessageBox)
from modules.demo_director import DemoDirector

SCENE_PRESETS = {
    "Przelot Bliski (Z=-140)": ("imported_verts", -140, True),
    "Obrót Bryły AGA (Z=-220)": ("torus_verts", -220, True),
    "Panorama Kosmosu (Z=-480)": ("v2_octa_verts", -480, True),
    "Czysta Bryła bez Gwiazd (Z=-180)": ("torus_verts", -180, False),
}

class DemoDirectorWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.director, self.project_dir, self.current_acts = DemoDirector(), None, []
        lay = QVBoxLayout(self); lay.setContentsMargins(6, 6, 6, 6); lay.setSpacing(6)
        top = QHBoxLayout(); self.file_box = QComboBox(); self.file_box.currentTextChanged.connect(self.on_file_changed)
        b_ref = QPushButton("Odśwież"); b_ref.clicked.connect(lambda: self.load_project(self.project_dir))
        top.addWidget(QLabel("Plik sceny:")); top.addWidget(self.file_box, 1); top.addWidget(b_ref); lay.addLayout(top)
        pr = QHBoxLayout(); pr.addWidget(QLabel("Preset:"))
        for pname in SCENE_PRESETS:
            b = QPushButton(pname); b.clicked.connect(lambda _, x=pname: self._apply_preset(x)); pr.addWidget(b)
        lay.addLayout(pr)
        self.acts_list = QListWidget(); self.acts_list.itemClicked.connect(self.on_act_clicked)
        self.acts_list.setStyleSheet("background:#060b19;color:#e2e8f0;border:1px solid #1e293b;border-radius:6px;font-family:Monospace;font-size:12px;")
        lay.addWidget(self.acts_list, 1)
        self.info_lbl = QLabel("Wybierz plik sceny i akt z listy powyzej")
        self.info_lbl.setStyleSheet("background:#0f172a;color:#38bdf8;border:1px solid #1e293b;padding:7px;border-radius:6px;font-weight:bold;font-size:12px;")
        lay.addWidget(self.info_lbl)
        self.code_preview = QTextEdit(); self.code_preview.setReadOnly(True); self.code_preview.setMaximumHeight(120)
        self.code_preview.setStyleSheet("background:#060b19;color:#94a3b8;border:1px solid #1e293b;border-radius:6px;font-family:Monospace;font-size:11px;padding:6px;")
        lay.addWidget(self.code_preview)
        form = QHBoxLayout()
        self.new_name = QLineEdit(); self.new_name.setPlaceholderText("Nazwa aktu (np. demo_act2_torus)")
        self.mesh_box = QComboBox(); self.mesh_box.addItems(["torus_verts", "v2_octa_verts", "imported_verts"])
        self.cam_spin = QSpinBox(); self.cam_spin.setRange(-2000, 2000); self.cam_spin.setValue(-180)
        self.stars_chk = QCheckBox("Gwiazdy 256"); self.stars_chk.setChecked(True)
        add_btn = QPushButton("+ Dodaj Akt"); add_btn.clicked.connect(self.add_act)
        form.addWidget(self.new_name, 2); form.addWidget(self.mesh_box, 1); form.addWidget(self.cam_spin); form.addWidget(self.stars_chk); form.addWidget(add_btn)
        lay.addLayout(form)

    def _apply_preset(self, pname):
        mesh, cam_z, stars = SCENE_PRESETS[pname]
        if self.mesh_box.findText(mesh) >= 0: self.mesh_box.setCurrentText(mesh)
        self.cam_spin.setValue(cam_z); self.stars_chk.setChecked(stars)
        self.info_lbl.setText(f"[PRESET] {pname} -> Bryla: {mesh} | Kamera Z: {cam_z} | Gwiazdy: {stars}")

    def load_project(self, project_dir):
        self.project_dir = project_dir; self.file_box.clear(); self.acts_list.clear(); self.code_preview.clear()
        if project_dir: self.file_box.addItems(self.director.scan_demo_files(project_dir))

    def on_file_changed(self, rel_path):
        self.acts_list.clear(); self.code_preview.clear()
        if not self.project_dir or not rel_path: return
        fp = os.path.join(self.project_dir, rel_path)
        self.current_acts = self.director.parse_acts(fp)
        for a in self.current_acts:
            self.acts_list.addItem(f"[AKT] {a['label']} | Obiekt: {a['mesh']} | Kam Z: {a['cam_oz']}")
        if os.path.isfile(fp):
            self.code_preview.setPlainText("\n".join(open(fp, encoding="utf-8", errors="ignore").read().splitlines()[:40]))

    def on_act_clicked(self, item):
        idx = self.acts_list.row(item)
        if 0 <= idx < len(self.current_acts):
            a = self.current_acts[idx]
            self.info_lbl.setText(f"Akt: {a['label']} | Bryla: {a['mesh']} | Kamera Z: {a['cam_oz']} | Gwiazdy: {a['stars']} | Z-Buf: {a['zbuf']}")

    def add_act(self):
        rel = self.file_box.currentText(); name = self.new_name.text().strip()
        if not self.project_dir or not rel or not name:
            QMessageBox.warning(self, "Brak danych", "Wpisz nazwe nowego aktu (np. demo_act2_v2)"); return
        ok, msg = self.director.append_new_act(self.project_dir, rel, name, self.mesh_box.currentText(), self.cam_spin.value(), self.stars_chk.isChecked())
        QMessageBox.information(self, "Rezyser Tech-Demo", msg); self.new_name.clear(); self.on_file_changed(rel)
