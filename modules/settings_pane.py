import json, os, re, shutil, subprocess
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox,
    QDoubleSpinBox, QPushButton, QCheckBox, QColorDialog, QMessageBox, QFileDialog, QInputDialog
)

class SettingsPane(QWidget):
    def __init__(self, studio_cfg, overlay_mgr, on_apply_fn, parent=None):
        super().__init__(parent)
        self.cfg, self.overlay, self.on_apply = studio_cfg, overlay_mgr, on_apply_fn
        lay = QVBoxLayout(self); lay.setSpacing(8)
        def row(lbl, w):
            r = QHBoxLayout(); l = QLabel(lbl); l.setMinimumWidth(205); r.addWidget(l); r.addWidget(w, 1); lay.addLayout(r)

        self.lang_box = QComboBox(); self.lang_box.addItems(["pl", "en"])
        self.lang_box.setCurrentText(self.cfg.data.get("lang", "pl"))
        row("Język / Language (PL/EN):", self.lang_box)

        self.layout_box = QComboBox(); self.layout_box.addItems(["2 Panele", "3 Panele", "Stream Twitch/YT"])
        self.layout_box.setCurrentText(self.cfg.data.get("layout_mode", "2 Panele"))
        row("Domyślny układ IDE:", self.layout_box)

        self.usb_edit = QLineEdit(self.cfg.data.get("usb_mount_base", f"/run/media/{os.environ.get('USER', 'user')}"))
        row("Ścieżka pendrive USB:", self.usb_edit)

        self.mem_spin = QDoubleSpinBox(); self.mem_spin.setRange(2.0, 128.0); self.mem_spin.setSingleStep(0.5)
        self.mem_spin.setValue(float(self.cfg.data.get("thea1200_max_mb", 7.5)))
        row("Limit ExpMem THEA1200 (MB):", self.mem_spin)

        self.stream_url = QLineEdit(self.cfg.data.get("stream_channel", "TWITCH / YOUTUBE LIVE"))
        row("Kanał Stream (Twitch / YT):", self.stream_url)

        self.stream_task = QLineEdit(self.cfg.data.get("stream_task", "68k AGA & THEA1200 Dev"))
        row("Cel na OBS Overlay:", self.stream_task)

        def_ami = "amiberry" if shutil.which("amiberry") else "flatpak run com.blitterstudio.amiberry"
        self.ami_cmd = QLineEdit(self.cfg.data.get("cmd_amiberry", def_ami)); row("Komenda Amiberry:", self.ami_cmd)
        self.fsuae_cmd = QLineEdit(self.cfg.data.get("cmd_fsuae", shutil.which("fs-uae") or "fs-uae")); row("Komenda FS-UAE:", self.fsuae_cmd)
        self.ra_cmd = QLineEdit(self.cfg.data.get("cmd_retroarch", shutil.which("retroarch") or "retroarch")); row("Komenda RetroArch:", self.ra_cmd)

        e_row = QHBoxLayout()
        b_ae = QPushButton("+ Dodaj Emulator..."); b_ae.clicked.connect(self.add_emu)
        b_de = QPushButton("Usuń Emulator..."); b_de.clicked.connect(self.del_emu)
        e_row.addWidget(b_ae); e_row.addWidget(b_de); lay.addLayout(e_row)

        p_row = QHBoxLayout()
        b_add = QPushButton("+ Dodaj Folder..."); b_add.clicked.connect(self.add_project)
        b_gh = QPushButton("+ Klonuj z GitHub..."); b_gh.clicked.connect(self.clone_github)
        p_row.addWidget(b_gh)
        b_del = QPushButton("Usuń Projekt..."); b_del.clicked.connect(self.remove_project)
        p_row.addWidget(b_add); p_row.addWidget(b_del); lay.addLayout(p_row)

        self.pe_box = QComboBox(); self.pe_box.addItems(list(self.cfg.data.get("projects", {}).keys()))
        self.pe_box.currentTextChanged.connect(self.load_project_editor)
        row("Edytuj Projekt (Theme/Moduły):", self.pe_box)
        th_row = QHBoxLayout()
        self.theme_edit = QLineEdit("#0b132b;#2563eb")
        b_bg = QPushButton("Kolor Tła"); b_bg.clicked.connect(lambda: self._pick_col(0))
        b_ac = QPushButton("Kolor Akcentu"); b_ac.clicked.connect(lambda: self._pick_col(1))
        th_row.addWidget(self.theme_edit, 1); th_row.addWidget(b_bg); th_row.addWidget(b_ac); lay.addLayout(th_row)
        mod_row = QHBoxLayout(); self.mod_chks = {}
        for m in ["Testy Emu", "Sceny", "Warsztat", "GitHub", "Prompty"]:
            c = QCheckBox(m); c.setChecked(True); self.mod_chks[m] = c; mod_row.addWidget(c)
        lay.addLayout(mod_row)
        b_sp = QPushButton("Zapisz Theme & Moduły Projektu"); b_sp.clicked.connect(self.save_project_editor)
        lay.addWidget(b_sp)
        if self.pe_box.count(): self.load_project_editor(self.pe_box.currentText())
        save_btn = QPushButton("Zapisz Ustawienia & Odśwież IDE"); save_btn.clicked.connect(self.save_all)
        lay.addWidget(save_btn); lay.addStretch(1)

    def _register_repo(self, folder, name, cmd):
        meta = os.path.join(folder, ".aurastudio.json")
        if not os.path.isfile(meta):
            with open(meta, "w", encoding="utf-8") as f:
                json.dump({"name": name, "theme": "#0b132b;#2563eb", "build_cmd": cmd or "make"}, f, indent=2)
        paths = self.cfg.data.setdefault("project_paths", [])
        if folder not in paths: paths.append(folder)
        self.cfg.save(); self.cfg.data = self.cfg.load()
        if callable(self.on_apply): self.on_apply()

    def clone_github(self):
        url, ok = QInputDialog.getText(self, "Klonuj z GitHub", "URL repozytorium (https://github.com...):")
        if not ok or not url.strip(): return
        base = QFileDialog.getExistingDirectory(self, "Wybierz katalog docelowy", os.path.expanduser("~"))
        if not base: return
        repo_name = url.strip().rstrip("/").split("/")[-1].removesuffix(".git")
        dest = os.path.join(base, repo_name)
        if not os.path.exists(dest):
            res = subprocess.run(["git", "clone", url.strip(), dest], capture_output=True, text=True)
            if res.returncode != 0: QMessageBox.warning(self, "Git Clone", res.stderr); return
        self._register_repo(dest, repo_name, "make")
        QMessageBox.information(self, "GitHub", f"Sklonowano i utworzono .aurastudio.json w {dest}")

    def add_emu(self):
        name, ok = QInputDialog.getText(self, "Nowy Emulator", "Nazwa profilu (np. WinUAE Wine | 68040):")
        if not ok or not name.strip(): return
        cmd, ok2 = QInputDialog.getText(self, "Komenda uruchomienia", "Komenda ({art} = ścieżka do .lha/.zip):", text="amiberry --autoload {art} -G")
        if not ok2 or not cmd.strip(): return
        emus = self.cfg.data.setdefault("custom_emus", {})
        emus[name.strip()] = {"cmd": cmd.strip(), "cpu": "68040", "jit": True, "fast": "8192"}
        self.cfg.save()
        if callable(self.on_apply): self.on_apply()
        QMessageBox.information(self, "Emulatory", f"Dodano profil: {name.strip()}")

    def del_emu(self):
        emus = self.cfg.data.get("custom_emus", {})
        if not emus: return
        name, ok = QInputDialog.getItem(self, "Usuń Emulator", "Wybierz profil:", list(emus.keys()), 0, False)
        if ok and name in emus:
            del emus[name]; self.cfg.save()
            if callable(self.on_apply): self.on_apply()

    def add_project(self):
        folder = QFileDialog.getExistingDirectory(self, "Wybierz katalog projektu", os.path.expanduser("~"))
        if not folder: return
        name, ok = QInputDialog.getText(self, "Nowy projekt", "Nazwa projektu:", text=os.path.basename(folder))
        if not ok or not name.strip(): return
        cmd, ok2 = QInputDialog.getText(self, "Komenda Build", "Polecenie budowania (opcjonalnie):", text="make")
        if not ok2: return
        slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", name.strip().lower())
        os.makedirs(getattr(self.cfg, "user_profiles_dir", os.path.expanduser("~/.aurastudio/profiles")), exist_ok=True)
        fp = os.path.join(getattr(self.cfg, "user_profiles_dir", os.path.expanduser("~/.aurastudio/profiles")), f"{slug}.json")
        data = {"name": name.strip(), "path": folder, "theme": "#0b132b;#2563eb", "build_cmd": cmd.strip() or "echo OK", "enabled": True}
        self._register_repo(folder, name.strip(), cmd.strip())
        QMessageBox.information(self, "Projekty", f"Dodano projekt: {name.strip()}")

    def remove_project(self):
        names = [k for k in self.cfg.data.get("projects", {}) if "Self-Dev" not in k]
        if not names: return
        name, ok = QInputDialog.getItem(self, "Usuń projekt", "Wybierz projekt do usunięcia:", names, 0, False)
        if not ok or not name: return
        for d in (getattr(self.cfg, "user_profiles_dir", os.path.expanduser("~/.aurastudio/profiles")), os.path.join(self.cfg.base_dir, "profiles")):
            for fn in os.listdir(d) if os.path.isdir(d) else []:
                fp = os.path.join(d, fn)
                if fn.endswith(".json") and json.load(open(fp, encoding="utf-8")).get("name") == name:
                    os.remove(fp)
        self.cfg.data = self.cfg.load()
        if callable(self.on_apply): self.on_apply()

    def save_all(self):
        self.cfg.data["lang"] = self.lang_box.currentText()
        self.cfg.data["layout_mode"] = self.layout_box.currentText()
        self.cfg.data["usb_mount_base"] = self.usb_edit.text().strip()
        self.cfg.data["cmd_amiberry"] = self.ami_cmd.text().strip()
        self.cfg.data["cmd_fsuae"] = self.fsuae_cmd.text().strip()
        self.cfg.data["cmd_retroarch"] = self.ra_cmd.text().strip()
        self.cfg.data["thea1200_max_mb"] = self.mem_spin.value()
        self.cfg.data["stream_channel"] = self.stream_url.text().strip()
        self.cfg.data["stream_task"] = self.stream_task.text().strip()
        self.cfg.save()
        if callable(self.on_apply): self.on_apply()
        QMessageBox.information(self, "Config", "Zapisano ustawienia (PL/EN, projekty, OBS)!")

    def _pick_col(self, idx):
        parts = (self.theme_edit.text().strip() or "#0b132b;#2563eb").split(";")
        if len(parts) < 2: parts = ["#0b132b", "#2563eb"]
        col = QColorDialog.getColor()
        if col.isValid():
            parts[idx] = col.name(); self.theme_edit.setText(";".join(parts[:2]))

    def _find_proj_files(self, name):
        res = []
        pdir = self.cfg.data.get("projects", {}).get(name, {}).get("path", "")
        if pdir and os.path.isdir(pdir): res.append(os.path.join(pdir, ".aurastudio.json"))
        for d in (getattr(self.cfg, "user_profiles_dir", os.path.expanduser("~/.aurastudio/profiles")), os.path.join(self.cfg.base_dir, "profiles")):
            for fn in os.listdir(d) if os.path.isdir(d) else []:
                fp = os.path.join(d, fn)
                if fn.endswith(".json"):
                    try:
                        with open(fp, encoding="utf-8") as f:
                            if json.load(f).get("name") == name: res.append(fp)
                    except Exception: pass
        return res

    def load_project_editor(self, name):
        if not name: return
        self.pe_box.blockSignals(True)
        if self.pe_box.findText(name) >= 0: self.pe_box.setCurrentText(name)
        self.pe_box.blockSignals(False)
        proj = self.cfg.data.get("projects", {}).get(name, {})
        th = proj.get("theme", "#0b132b;#2563eb"); tabs = proj.get("tabs")
        for fp in self._find_proj_files(name):
            if os.path.isfile(fp):
                try:
                    with open(fp, encoding="utf-8") as f: jd = json.load(f)
                    th = jd.get("theme", th); tabs = jd.get("tabs", tabs)
                except Exception: pass
        self.theme_edit.setText(th)
        for m, chk in self.mod_chks.items(): chk.setChecked(True if not tabs else (m in tabs))

    def save_project_editor(self):
        name = self.pe_box.currentText()
        if not name: return
        th = self.theme_edit.text().strip() or "#0b132b;#2563eb"
        tabs = [m for m, c in self.mod_chks.items() if c.isChecked()]
        for fp in self._find_proj_files(name):
            jd = {}
            if os.path.isfile(fp):
                try:
                    with open(fp, encoding="utf-8") as f: jd = json.load(f)
                except Exception: pass
            jd.setdefault("name", name); jd["theme"] = th; jd["tabs"] = tabs
            with open(fp, "w", encoding="utf-8") as f: json.dump(jd, f, indent=2, ensure_ascii=False)
        self.cfg.data = self.cfg.load()
        if callable(self.on_apply): self.on_apply()
        QMessageBox.information(self, "Projekt", f"Zapisano motyw i moduły dla: {name}")
