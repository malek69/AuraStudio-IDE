import sys, os, subprocess
from PySide6.QtWidgets import (QApplication, QMainWindow, QSplitter, QWidget, QVBoxLayout,
                           QHBoxLayout, QPushButton, QComboBox, QTabWidget, QTextEdit, QLabel, QMessageBox, QListWidget, QInputDialog)
from PySide6.QtCore import QUrl, Qt
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage
from tools.project_registry import ProjectRegistry
from tools.engine_tracker import EngineDriftTracker
from core.patcher import TimeMachinePatcher
from core.web_bridge import WebChatBridge
from modules.web_pane import CustomChatPane
from modules.thea1200_deploy import Thea1200Deployer
from modules.emu_telemetry import EmuTelemetry
from modules.script_importer import DesktopScriptImporter
from modules.github_docs import GitHubDocsManager
from modules.audio_player import AmigaAudioManager
from modules.demo_director_ui import DemoDirectorWidget
from modules.drift_ui import DriftSyncWidget

class AuraStudioIDE(QMainWindow):
    def __init__(self):
        super().__init__()
        self.registry = ProjectRegistry()
        self.tracker = EngineDriftTracker()
        self.deployer = Thea1200Deployer()
        self.telemetry = EmuTelemetry()
        self.importer = DesktopScriptImporter()
        self.docs = GitHubDocsManager()
        self.audio = AmigaAudioManager()
        self.setWindowTitle("AuraStudio-IDE v0.6 - THEA1200 & Amiga ADA")
        self.resize(1680, 980)
        splitter = QSplitter(Qt.Horizontal)
        profile = QWebEngineProfile("AuraStudioProfile", self)
        profile.setPersistentStoragePath(os.path.expanduser("~/.aurastudio/webprofile"))
        self.web = QWebEngineView()
        self.web.setPage(QWebEnginePage(profile, self.web))
        self.web.setUrl(QUrl("https://gemini.google.com"))
        self.bridge = WebChatBridge(self.web, lambda: os.path.expanduser("~/AuraStudio-IDE"), self.on_bridge_done)
        splitter.addWidget(self.web)

        right = QWidget()
        ray = QVBoxLayout(right)
        ray.setSpacing(10)
        ray.setContentsMargins(12, 12, 12, 12)
        top = QHBoxLayout()
        self.project_box = QComboBox()
        self.project_box.addItems(self.registry.get_active_projects())
        self.project_box.currentTextChanged.connect(self.on_project_changed)
        lbl_p = QLabel("Projekt:")
        lbl_p.setStyleSheet("font-size: 16px; font-weight: bold;")
        top.addWidget(lbl_p)
        top.addWidget(self.project_box, 1)
        ray.addLayout(top)

        self.emu_label = QLabel()
        ray.addWidget(self.emu_label)

        self.tabs = QTabWidget()
        self.demo_ui = DemoDirectorWidget()
        self.tabs.addTab(self.demo_ui, "Rezyser Scen / Tech-Demo")

        game_tab = QWidget()
        glay = QVBoxLayout(game_tab)
        wb_btn = QPushButton("Otworz Warsztat Statkow (Port 8766)")
        wb_btn.clicked.connect(self.launch_workbench)
        self.audio_list = QListWidget()
        self.audio_list.itemClicked.connect(lambda i: self.audio.play_sample(os.path.join(self.current_pdir, i.text())) if self.current_pdir else None)
        glay.addWidget(wb_btn)
        glay.addWidget(QLabel("Dzwieki Betty i SFX (Kliknij, aby odsluchac):"))
        glay.addWidget(self.audio_list)
        self.tabs.addTab(game_tab, "Warsztat Gry & Audio")

        prog_tab = QWidget()
        play = QVBoxLayout(prog_tab)
        self.drift_ui = DriftSyncWidget()
        play.addWidget(self.drift_ui, 2)
        self.progress_view = QTextEdit()
        self.progress_view.setReadOnly(True)
        sync_eng_btn = QPushButton("Przenies Zmiany do Silnika (Aura3D)")
        sync_eng_btn.clicked.connect(self.sync_engine_diffs)
        docs_btn = QPushButton("Generuj CHANGELOG (PL+EN)")
        docs_btn.clicked.connect(self.generate_docs)
        play.addWidget(self.progress_view)
        play.addWidget(sync_eng_btn)
        play.addWidget(docs_btn)
        self.tabs.addTab(prog_tab, "Postep & GitHub")
        ray.addWidget(self.tabs)

        btns = QHBoxLayout()
        for label, fn in [("Zastosuj z Czatu", lambda: self.bridge.pull_from_clipboard()), ("Uruchom Emu", self.run_build), ("THEA1200 USB", self.deploy_usb), ("Cofnij (Git)", self.undo_last), ("Import .sh", self.import_sh)]:
            b = QPushButton(label)
            b.clicked.connect(fn)
            btns.addWidget(b)
        ray.addLayout(btns)

        splitter.addWidget(right)
        splitter.setSizes([840, 840])
        self.setCentralWidget(splitter)
        self.current_pdir = None
        self.current_diffs = []
        self.on_project_changed(self.project_box.currentText())

    def on_bridge_done(self, ok, msg):
        QMessageBox.information(self, "AI Bridge", msg)

    def on_project_changed(self, name):
        proj = self.registry.projects[name]
        bg, ac = proj["theme"].split(";")
        qss = open(os.path.join(os.path.dirname(__file__), "theme.qss"), "r", encoding="utf-8").read().replace("#0b132b", bg).replace("#2563eb", ac).replace("#38bdf8", ac)
        self.setStyleSheet(qss)
        self.current_pdir = self.registry.find_local_path(name)
        info = self.telemetry.parse_config(project_dir=self.current_pdir)
        self.emu_label.setText(f"FS-UAE: {info['processor']}  |  JIT: {info['jit']}  |  Chip: { info['chip_ram'] }  |  Fast: {info['fast_ram']}")
        self.emu_label.setStyleSheet(f"background: #0f172a; color: #38bdf8; border: 1px solid {ac}; padding: 10px; border-radius: 6px; font-size: 15px; font-weight: bold;")
        eng_dir = self.registry.find_local_path("Aura3D AGA Engine")
        self.current_diffs = self.tracker.compare_game_with_engine(self.current_pdir, eng_dir) if "Solaris" in name else []
        radar = "" if not self.current_diffs else "=== RADAR ZMIAN SILNIKA W GRZE ===\n" + "\n".join([f"{d['status']}: {d['rel']}" for d in self.current_diffs]) + "\n\n"
        self.drift_ui.refresh(self.current_pdir, eng_dir)
        self.progress_view.setPlainText(self.docs.get_progress_summary(self.current_pdir))
        self.demo_ui.load_project(self.current_pdir)
        self.audio_list.clear()
        for a in self.audio.scan_audio(self.current_pdir):
            self.audio_list.addItem(a["path"])
        self.tabs.setCurrentIndex(0 if "Aura3D" in name else 1)

    def sync_engine_diffs(self):
        if not self.current_diffs:
            QMessageBox.information(self, "Radar Silnika", "Brak niezsynchronizowanych zmian silnika (engine/audio/tools).")
            return
        for d in self.current_diffs:
            self.tracker.push_to_engine(d["game_file"], d["engine_file"])
        QMessageBox.information(self, "Radar Silnika", f"Zsynchronizovano: {len(self.current_diffs)} plikow silnika!")
        self.on_project_changed(self.project_box.currentText())

    def launch_workbench(self):
        if self.current_pdir:
            wb = os.path.join(self.current_pdir, "tools", "solaris_workbench.py")
            if os.path.exists(wb):
                subprocess.Popen(["python3", wb], cwd=self.current_pdir)

    def generate_docs(self):
        if not self.current_pdir: return
        ver, ok = QInputDialog.getText(self, "Wersja", "Podaj0numer wersji (np. v2.0.4):")
        if ok and ver:
            s = self.progress_view.toPlainText()
            _, msg = self.docs.append_changelog(self.current_pdir, ver, s, s)
            QMessageBox.information(self, "GitHub Docs", msg)

    def run_build(self):
        cmd = self.registry.projects[self.project_box.currentText()]["build_cmd"]
        if self.current_pdir: subprocess.Popen(cmd, shell=True, cwd=self.current_pdir)

    def deploy_usb(self):
        if self.current_pdir:
            _, msg = self.deployer.deploy_project(self.current_pdir, self.project_box.currentText().replace(":", "").replace(" ", "_"))
            QMessageBox.information(self, "THEA1200 USB", msg)

    def undo_last(self):
        if self.current_pdir:
            _, msg = TimeMachinePatcher(self.current_pdir).undo_last()
            QMessageBox.information(self, "Time Machine", msg)

    def import_sh(self):
        items = self.importer.archive_desktop_scripts()
        QMessageBox.information(self, "Import .sh", f"Zaarchiwizowano: {len(items)} skryptow")

    def closeEvent(self, e):
        self.web.setPage(None)
        super().closeEvent(e)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = AuraStudioIDE()
    win.show()
    sys.exit(app.exec())
