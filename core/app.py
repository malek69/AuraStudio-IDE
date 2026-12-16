import sys, os, subprocess
from PySide6.QtWidgets import (QApplication, QMainWindow, QSplitter, QWidget, QVBoxLayout,
                           QHBoxLayout, QPushButton, QComboBox, QTabWidget, QTextEdit, QLabel, QMessageBox)
from PySide6.QtCore import QUrl, Qt
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage
from tools.project_registry import ProjectRegistry
from core.patcher import TimeMachinePatcher
from modules.thea1200_deploy import Thea1200Deployer
from modules.emu_telemetry import EmuTelemetry
from modules.script_importer import DesktopScriptImporter
from modules.github_docs import GitHubDocsManager
from modules.studio_3d import Studio3DManager
from modules.twitch_overlay import TwitchOverlayManager
class AuraStudioIDE(QMainWindow):
    def __init__(self):
        super().__init__()
        self.registry = ProjectRegistry()
        self.deployer = Thea1200Deployer()
        self.telemetry = EmuTelemetry()
        self.importer = DesktopScriptImporter()
        self.docs = GitHubDocsManager()
        self.s3d = Studio3DManager()
        self.twitch = TwitchOverlayManager()
        self.setWindowTitle("AuraStudio-IDE v0.2 - THEA1200 & Amiga ADA")
        self.resize(1650, 960)
        splitter = QSplitter(Qt.Horizontal)
        profile = QWebEngineProfile("AuraStudioProfile", self)
        profile.setPersistentStoragePath(os.path.expanduser("~/.aurastudio/webprofile"))
        self.web = QWebEngineView()
        self.web.setPage(QWebEnginePage(profile, self.web))
        self.web.setUrl(QUrl("https://gemini.google.com"))
        splitter.addWidget(self.web)
        right_panel = QWidget()
        rayout = QVBoxLayout(right_panel)
        top_bar = QHBoxLayout()
        self.project_box = QComboBox()
        self.project_box.addItems(list(self.registry.projects.keys()))
        self.project_box.currentTextChanged.connect(self.om_project_changed)
        top_bar.addWidget(QLabel("Projekt:"))
        top_bar.addWidget(self.project_box, 1)
        rayout.addLayout(top_bar)
        self.emu_label = QLabel()
        rayout.addWidget(self.emu_label)
        tabs = QTabWidget()
        self.roadmap_view = QTextEdit()
        self.roadmap_view.setReadOnly(True)
        self.load_roadmap()
        tabs.addTab(self.roadmap_view, "Roadmapa")
        self.progress_view = QTextEdit()
        self.progress_view.setReadOnly(True)
        tabs.addTab(self.progress_view, "Postep & GitHub")
        self.models_view = QTextEdit()
        self.models_view.setReadOnly(True)
        tabs.addTab(self.models_view, "3D Studio (Flota)")
        self.scripts_list = QTextEdit()
        self.scripts_list.setReadOnly(True)
        tabs.addTab(self.scripts_list, "Skrypty Pulpitu")
        rayout.addWidget(tabs)
        btn_bar = QHBoxLayout()
        for label, fn in [("Zrubuj i Odpal Emu", self.run_build), ("Zgraj na THEA1200 USB", self.deploy_usb),
                          ("Cofnij Zmiane (Git)", self.undo_last), ("Importuj .sh z Pulpitu", self.import_sh),
                          ("Odswiez OBS Twitch", self.update_obs)]:
            b = QPushButton(label)
            b.clicked.connect(fn)
            btn_bar.addWidget(b)
        rayout.addLayout(btn_bar)
        splitter.addWidget(right_panel)
        splitter.setSizes([850, 800])
        self.setCentralWidget(splitter)
        self.om_project_changed(self.project_box.currentText())
    def om_project_changed(self, name):
        proj = self.registry.projects[name]
        bg, ac = proj["theme"].split(";")
        self.setStyleSheet(f"QMainWindow, QWidget { background: {bg}; color: #e0e6ed; font-family: sans-serif; } QPushButton { background: #1e292b; border: 1px solid {ac}; padding: 7px 10px; border-radius: 6px; } QPushButton:hover { background: {ac}; }")
        pdir = self.registry.find_local_path(name)
        info = self.telemetry.parse_config(project_dir=pdir)
        hw = f"ESP-UAE: {info['processor']} | JIT: {info['jit']} | Chip: { info['chip_ram'] } | Fast: {info['fast_ram']} | Kick: {info['kickstart']}"
        self.emu_label.setText(hw)
        self.emu_label.setStyleSheet(f"background: #1e292b; border: 1px solid {ac}; padding: 8px; border-radius: 6px; font-weight: bold;")
        self.progress_view.setPlainText(self.docs.get_progress_summary(pdir))
        models = self.s3d.scan_models(pdir)
        mtxt = "\n".join([f"{m['basename' if 'basename' in m else 'name']} ({m['size_kb']} KB) - [{ m['path'] }]" for m in models]) if models else "Brak modelow 3D wfolderze projektu"
        self.models_view.setPlainText(mtxt)
        self.twitch.update_overlay(name, "Praca w AuraStudio-IDE", hw)
    def load_roadmap(self):
        path = os.path.join(os.path.dirname(__file__), "..", "ROADMAP.md")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                self.roadmap_view.setPlainText(f.read())
    def run_build(self):
        name = self.project_box.currentText()
        pdir = self.registry.find_local_path(name)
        cmd = self.registry.projects[name]["build_cmd"]
        if pdir and os.path.exists(pdir):
            subprocess.Popen(cmd, shell=True, cwd=pdir)
        else:
            QMessageBox.warning(self, "Brak folderu", f"Nie znaleziono folderu projektu: {name}")
    def deploy_usb(self):
        name = self.project_box.currentText()
        pdir = self.registry.find_local_path(name)
        if pdir:
            ok, msg = self.deployer.deploy_project(pdir, name.replace(":", "").replace(" ", "_"))
            QMessageBox.information(self, "THEA1200 USB", msg)
    def undo_last(self):
        name = self.project_box.currentText()
        pdir = self.registry.find_local_path(name)
        if pdir:
            ok, msg = TimeMachinePatcher(pdir).undo_last()
            QMessageBox.information(self, "Time Machine", msg)
    def import_sh(self):
        items = self.importer.archive_desktop_scripts()
        txt = "\n".join([i["name"] for i in items]) if items else "Brak skryptow .sh na pulpicie"
        self.scripts_list.setPlainText(txt)
    def update_obs(self):
        name = self.project_box.currentText()
        p = self.twitch.update_overlay(name, "Budowanie na zywo", self.emu_label.text())
        QMessageBox.information(self, "OBS Overlay", f"Zaktualizowano nakladke OBS:\n {p}")
if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = AuraStudio-IDE()
    win.show()
    sys.exit(app.exec())
