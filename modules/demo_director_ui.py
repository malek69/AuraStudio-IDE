import os
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QListWidget, QLineEdit, QPushButton, QSpinBox, QCheckBox, QTextEdit, QMessageBox)
from modules.demo_director import DemoDirector

SCENE_PRESETS = {
    "Przelot Bliski (Z=-140)": ("imported_verts", -140, True),
    "Obrót Bryły AGA (Z=-220)": ("torus_verts", -220, True),
    "Panorama Kosmosu (Z=-480)": ("v2_octa_verts", -480, True),
    "Czysta Bryła (Z=-180)": ("torus_verts", -180, False),
}

class DemoDirectorWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.director, self.project_dir, self.current_acts = DemoDirector(), None, []
        lay = QVBoxLayout(self); lay.setContentsMargins(6, 6, 6, 6); lay.setSpacing(6)
        self.guide_lbl = QLabel("1. Wybierz plik cutscenki -> 2. Kliknij akt lub użyj presetu -> 3. Wpisz nazwę i kliknij + Dodaj Akt")
        self.guide_lbl.setStyleSheet("color:#94a3b8;font-size:11px;padding:2px;")
        lay.addWidget(self.guide_lbl)
        top = QHBoxLayout(); self.file_box = QComboBox(); self.file_box.currentTextChanged.connect(self.on_file_changed)
        b_ref = QPushButton("Odśwież"); b_ref.clicked.connect(lambda: self.load_project(self.project_dir))
        top.addWidget(QLabel("Plik:")); top.addWidget(self.file_box, 1); top.addWidget(b_ref); lay.addLayout(top)
        self.pr_w = QWidget(); pr = QHBoxLayout(self.pr_w); pr.setContentsMargins(0,0,0,0); pr.addWidget(QLabel("Preset:"))
        for pname in SCENE_PRESETS:
            b = QPushButton(pname); b.clicked.connect(lambda _, x=pname: self._apply_preset(x)); pr.addWidget(b)
        lay.addWidget(self.pr_w)
        self.acts_list = QListWidget(); self.acts_list.itemClicked.connect(self.on_act_clicked)
        self.acts_list.setStyleSheet("background:#060b19;color:#e2e8f0;border:1px solid #1e293b;border-radius:6px;font-family:Monospace;font-size:12px;")
        lay.addWidget(self.acts_list, 1)
        self.info_lbl = QLabel("Wybierz plik sceny lub moduł z listy powyżej")
        self.info_lbl.setStyleSheet("background:#0f172a;color:#38bdf8;border:1px solid #1e293b;padding:7px;border-radius:6px;font-weight:bold;font-size:12px;")
        lay.addWidget(self.info_lbl)
        self.code_preview = QTextEdit(); self.code_preview.setReadOnly(True); self.code_preview.setMaximumHeight(120)
        self.code_preview.setStyleSheet("background:#060b19;color:#94a3b8;border:1px solid #1e293b;border-radius:6px;font-family:Monospace;font-size:11px;padding:6px;")
        lay.addWidget(self.code_preview)
        self.form_w = QWidget(); form = QHBoxLayout(self.form_w); form.setContentsMargins(0, 0, 0, 0)
        self.new_name = QLineEdit(); self.new_name.setPlaceholderText("Nazwa nowego aktu (np. demo_act2_torus)")
        self.mesh_box = QComboBox(); self.mesh_box.addItems(["torus_verts", "v2_octa_verts", "imported_verts"])
        self.cam_spin = QSpinBox(); self.cam_spin.setRange(-2000, 2000); self.cam_spin.setValue(-180)
        self.stars_chk = QCheckBox("Gwiazdy 256"); self.stars_chk.setChecked(True)
        add_btn = QPushButton("+ Dodaj Akt"); add_btn.clicked.connect(self.add_act)
        form.addWidget(self.new_name, 2); form.addWidget(self.mesh_box, 1); form.addWidget(self.cam_spin); form.addWidget(self.stars_chk); form.addWidget(add_btn)
        lay.addWidget(self.form_w)

    def _apply_preset(self, pname):
        mesh, cam_z, stars = SCENE_PRESETS[pname]
        if self.mesh_box.findText(mesh) >= 0: self.mesh_box.setCurrentText(mesh)
        self.cam_spin.setValue(cam_z); self.stars_chk.setChecked(stars)
        self.info_lbl.setText(f"[PRESET] {pname} -> Bryła: {mesh} | Kamera Z: {cam_z} | Gwiazdy: {stars}")

    def load_project(self, project_dir):
        self.project_dir = project_dir; self.file_box.clear(); self.acts_list.clear(); self.code_preview.clear()
        if not project_dir: return
        is_ide = os.path.basename(project_dir) == "AuraStudio-IDE"
        self.form_w.setVisible(not is_ide); self.pr_w.setVisible(not is_ide)
        if is_ide:
            self.guide_lbl.setText("Tryb Self-Dev IDE: Inspektor modułów UI (core/*.py oraz modules/*.py)")
            mods = [f"{d}/{f}" for d in ("core", "modules") for f in sorted(os.listdir(os.path.join(project_dir, d))) if f.endswith(".py")]
            self.file_box.addItems(mods)
        else:
            self.guide_lbl.setText("1. Wybierz plik cutscenki -> 2. Kliknij akt lub preset kamery -> 3. Wpisz nazwę i kliknij + Dodaj Akt")
            self.file_box.addItems(self.director.scan_demo_files(project_dir))

    def on_file_changed(self, rel_path):
        self.acts_list.clear(); self.code_preview.clear()
        if not self.project_dir or not rel_path: return
        fp = os.path.join(self.project_dir, rel_path)
        if os.path.isfile(fp):
            with open(fp, encoding="utf-8", errors="ignore") as f: lines = f.read().splitlines()
            self.code_preview.setPlainText("\n".join(lines[:45]))
            self.info_lbl.setText(f"Moduł: {rel_path} ({len(lines)} linii)")
            if os.path.basename(self.project_dir) == "AuraStudio-IDE":
                for ln in lines:
                    st = ln.strip()
                    if st.startswith(("class ", "def ")): self.acts_list.addItem(st)
        if os.path.basename(self.project_dir) != "AuraStudio-IDE":
            self.current_acts = self.director.parse_acts(fp)
            for a in self.current_acts:
                self.acts_list.addItem(f"[AKT] {a['label']} | Obiekt: {a['mesh']} | Kam Z: {a['cam_oz']}")

    def on_act_clicked(self, item):
        idx = self.acts_list.row(item)
        if 0 <= idx < len(self.current_acts):
            a = self.current_acts[idx]
            self.info_lbl.setText(f"Akt: {a['label']} | Bryła: {a['mesh']} | Kamera Z: {a['cam_oz']} | Gwiazdy: {a['stars']} | Z-Buf: {a['zbuf']}")

    def add_act(self):
        rel = self.file_box.currentText(); name = self.new_name.text().strip()
        if not self.project_dir or not rel or not name:
            QMessageBox.warning(self, "Brak danych", "Wpisz nazwę nowego aktu (np. demo_act2_v2)"); return
        ok, msg = self.director.append_new_act(self.project_dir, rel, name, self.mesh_box.currentText(), self.cam_spin.value(), self.stars_chk.isChecked())
        QMessageBox.information(self, "Reżyser Tech-Demo", msg); self.new_name.clear(); self.on_file_changed(rel)
