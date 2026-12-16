import os
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QListWidget,
                               QPushButton, QLabel, QComboBox, QSpinBox, QCheckBox, QLineEdit, QMessageBox)
from modules.demo_director import DemoDirector

class DemoDirectorWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.director = DemoDirector()
        self.project_dir = None
        lay = QVBoxLayout(self)

        top = QHBoxLayout()
        self.file_box = QComboBox()
        self.file_box.currentTextChanged.connect(self.on_file_changed)
        top.addWidget(QLabel("Plik sceny:"))
        top.addWidget(self.file_box, 1)
        lay.addLayout(top)

        self.acts_list = QListWidget()
        self.acts_list.itemClicked.connect(self.on_act_clicked)
        lay.addWidget(self.acts_list)

        self.info_lbl = QLabel("Wybierz plik sceny i akt z listy powyzej")
        self.info_lbl.setStyleSheet("background: #1e293b; padding: 8px; border-radius: 6px;")
        lay.addWidget(self.info_lbl)

        form = QHBoxLayout()
        self.new_name = QLineEdit()
        self.new_name.setPlaceholderText("Nazwa nowego aktu (np. demo_act2_torus)")
        self.mesh_box = QComboBox()
        self.mesh_box.addItems(["torus_verts", "v2_octa_verts", "imported_verts"])
        self.cam_spin = QSpinBox()
        self.cam_spin.setRange(-2000, 2000)
        self.cam_spin.setValue(-180)
        self.stars_chk = QCheckBox("Gwiazdy 256")
        self.stars_chk.setChecked(True)
        add_btn = QPushButton("+ Dodaj Akt")
        add_btn.clicked.connect(self.add_act)

        form.addWidget(self.new_name, 2)
        form.addWidget(self.mesh_box, 1)
        form.addWidget(self.cam_spin)
        form.addWidget(self.stars_chk)
        form.addWidget(add_btn)
        lay.addLayout(form)

    def load_project(self, project_dir):
        self.project_dir = project_dir
        self.file_box.clear()
        self.acts_list.clear()
        if project_dir:
            self.file_box.addItems(self.director.scan_demo_files(project_dir))

    def on_file_changed(self, rel_path):
        self.acts_list.clear()
        if not self.project_dir or not rel_path:
            return
        self.current_acts = self.director.parse_acts(os.path.join(self.project_dir, rel_path))
        for a in self.current_acts:
            self.acts_list.addItem(f"[AKT] {a['label']} | Obiekt: {a['mesh']} | Kam Z: {a['cam_oz']}")

    def on_act_clicked(self, item):
        idx = self.acts_list.row(item)
        if 0 <= idx < len(self.current_acts):
            a = self.current_acts[idx]
            self.info_lbl.setText(f"Akt: {a['label']} | Bryla: {a['mesh']} | Kamera Z: {a['cam_oz']} | Gwiazdy: {a['stars']} | Z-Buf: {a['zbuf']}")

    def add_act(self):
        rel = self.file_box.currentText()
        name = self.new_name.text().strip()
        if not self.project_dir or not rel or not name:
            QMessageBox.warning(self, "Brak danych", "Wpisz nazwe nowego aktu (np. demo_act2_v2)")
            return
        ok, msg = self.director.append_new_act(
            self.project_dir, rel, name, self.mesh_box.currentText(),
            self.cam_spin.value(), self.stars_chk.isChecked()
        )
        QMessageBox.information(self, "Rezyser Tech-Demo", msg)
        self.on_file_changed(rel)
