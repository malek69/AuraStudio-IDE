import sys, os, subprocess
from PySide6.QtWidgets import (QApplication, QMainWindow, QSplitter, QWidget, QVBoxLayout,
                           QHBoxLayout, QPushButton, QComboBox, QTabWidget, QTextEdit, QLabel, QMessageBox, QListWidget, QInputDialog)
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
from modules.viewer_3d import Viewer3DWidget
from modules.audio_player import AmigaAudioManager
class AuraStudioIDE(QMainWindow):
    def __init__(self):
        super().__init__()
        self.registry = ProjectRegistry()
        self.deployer = Thea1200Deployer()
        self.telemetry = EmuTelemetry()
        self.importer = DesktopScriptImporter()
        self.docs = GitHubDocsManager()
        self.s3d = Studio3DManager()
        self.audio = AmigaAudioManager()
        self.setWindowTitle("AuraStudio-IDE v0.3 - THEA1200 & Amiga ADA")
        self.resize(1680, 980)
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
        s3d_tab = QWidget()
        s3d_layout = QVBoxLayout(s3d_tab)
        self.models_list = QListWidget()
        self.models_list.itemClicked.connect(self.om_model_selected)
        self.viewer3d = Viewer3DWidget()
        s3d_layout.addWidget(self.models_list)
        s3d_layout.addWidget(self.viewer3d)
        tabs.addTab(s3d_tab, "3D Studio (Flota)")
        self.audio_list = QListWidget()
        self.audio_list.itemClicked.connect(self.om_audio_selected)
        tabs.addTab(self.audio_list, "Audio (Betty & SFX)")
        prog_tab = QWidget()
        prog_layout = QVBoxLayout(prog_tab)
        self.progress_view = QTextEdit()
        self.progress_view.setReadOnly(True)
        docs_btn = QPushButton("Generuj CHANGELOG (PL+EN)")
        docs_btn.clicked.connect(self.generate_docs)
        prog_layout.addWidget(self.progress_view)
        prog_layout.addWidget(docs_btn)
        tabs.addTab(prog_tab, "Postep & GitHub")
        self.roadmap_view = QTextEdit()
        self.roadmap_view.setReadOnly(True)
        self.load_roadmap()
        tabs.addTab(self.roadmap_view, "Roadmapa")
        rayout.addWidget(tabs)
        btn_bar = QHBoxLayout()
        for label, fn in [("Zrubuj i Odpal Emu", self.run_build), ("Zgraj na THEA1200 USB", self.deploy_usb),
                          ("Cofnij Zmiane (Git)", self.undo_last), ("Importuj .sh z Pulpitu", self.import_sh)]:
            b = QPushButton(label)
            b.clicked.connect(fn)
            btn_bar.addWidget(b)
        rayout.addLayout(btn_bar)
        splitter.addWidget(right_panel)
        splitter.setSizes([840, 840])
        self.setCentralWidget(splitter)
        self.current_pdir = None
        self.om_project_changed(self.project_box.currentText())
    def om_project_changed(self, name):
        proj = self.registry.projects[name]
        bg, ac = proj["theme"].split(";")
        self.setStyleSheet(f"QMainWindow, QWidget { background: {bg}; color: #e0e6ed; font-family: sans-serif; } QPushButton { background: #1e292b; border: 1px solid {ac}; padding: 7px 10px; border-radius: 6px; } QPushButton:hover { background: {ac}; }")
        self.current_pdir = self.registry.find_local_path(name)
        info = self.telemetry.parse_config(project_dir=self.current_pdir)
        hw = f"FS-UAE: {info['processor']} | JIT: {info['jit']} | Chip: { info['chip_ram'] } | Fast: {info['fast_ram']} | Kick: {info['kickstart']}"
        self.emu_label.setText(hw)
        self.emu_label.setStyleSheet(f"background: #1e292b; border: 1px solid {ac}; padding: 8px; border-radius: 6px; font-weight: bold;")
        self.progress_view.setPlainText(self.docs.get_progress_summary(self.current_pdir))
        self.models_list.clear()
        for m in self.s3d.scan_models(self.current_pdir):
            self.models_list.addItem(f"{m['path']} | {m['size_kb']} KB")
        self.audio_list.clear()
        for a in self.audio.scan_audio(self.current_pdir):
            self.audio_list.addItem(a["path"])
    def om_model_selected(self, item):
        if self.current_pdir:
            rel = item.text().split(" | ")[0]
            self.viewer3d.load_from_file(os.path.join(self.current_pdir, rel))
    def om_audio_selected(self, item):
        if self.current_pdir:
            self.audio.play_sample(os.path.join(self.current_pdir, item.text()))
    def generate_docs(self):
        if not self.current_pdir:
            return
        ver, ok = QInputDialog.getText(self, "Wersja", "Podaj numer wersji (np. v2.0.4):")
        if ok and ver:
            sum = self.progress_view.toPlainText()
            _, msg = self.docs.append_changelog(self.current_pdir, ver, sum, sum)
            QMessageBox.information(self, "GetHeb Docs", msg)
    def load_roadmap(self):
        path = os.path.join(os.path.dirname(__file__), "..", "ROADMAP.md")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                self.roadmap_view.setPlainU•áĞ¡˜¹É•… ¤¤(€€€‘•˜ÉÕ¹}‰Õ¥±¡Í•±˜¤è(€€€€€€€¹…µ”€ôÍ•±˜¹ÁÉ½©•Ñ}‰½à¹ÕÉÉ•¹ÑQ•áĞ ¤(€€€€€€€µ€ôÍ•±˜¹É•¥ÍÑÉä¹ÁÉ½©•ÑÍm¹…µ•ul‰‰Õ¥±‘}µ‰t(€€€€€€€¥˜Í•±˜¹ÕÉÉ•¹Ñ}Á‘¥Èè(€€€€€€€€€€€ÍÕ‰ÁÉ½•ÍÌ¹A½Á•¸¡µ°Í¡•±°õQÉÕ”°İõÍ•±˜¹ÕÉÉ•¹Ñ}Á‘¥È¤(€€€‘•˜‘•Á±½å}ÕÍˆ¡Í•±˜¤è(€€€€€€€¹…µ”€ôÍ•±˜¹ÁÉ½©•Ñ}‰½à¹ÕÉÉ•¹ÑQ•áĞ ¤(€€€€€€€¥˜Í•±˜¹ÕÉÉ•¹Ñ}Á‘¥Èè(€€€€€€€€€€€½¬°µÍœ€ôÍ•±˜¹‘•Á±½å•È¹‘•Á±½å}ÁÉ½©•Ğ¡Í•±˜¹ÕÉÉ•¹Ñ}Á‘¥È°¹…µ”¹É•Á±…” ˆèˆ°€ˆˆ¤¹É•Á±…” ˆ€ˆ°€‰|ˆ¤¤(€€€€€€€€€€€E5•ÍÍ…•	½à¹¥¹™½Éµ…Ñ¥½¸¡Í•±˜°€‰Q!ÄÈÀÀUMˆ°µÍœ¤(€€€‘•˜Õ¹‘½}±…ÍĞ¡Í•±˜¤è(€€€€€€€¥˜Í•±˜¹ÕÉÉ•¹Ñ}Á‘¥Èè(€€€€€€€€€€€½¬°µÍœ€ôQ¥µ•5…¡¥¹•A…Ñ¡•È¡Í•±˜¹ÕÉÉ•¹Ñ}Á‘¥È¤¹Õ¹‘½}±…ÍĞ ¤(€€€€€€€€€€€E5•ÍÍ…•	½à¹¥¹™½Éµ…Ñ¥½¸¡Í•±˜°€‰Q¥µ”5…¡¥¹”ˆ°µÍœ¤(€€€‘•˜¥µÁ½ÉÑ}Í ¡Í•±˜¤è(€€€€€€€¥Ñ•µÌ€ôÍ•±˜¹¥µÁ½ÉÑ•È¹…É¡¥Ù•}‘•Í­Ñ½Á}ÍÉ¥ÁÑÌ ¤(€€€€€€€E5•ÍÍ…•	½à¹¥¹™½Éµ…Ñ¥½¸¡Í•±˜°€‰M­ÉåÁÑäAÕ±Á¥ÑÔˆ°˜‰i……É¡¥İ¥é½İ…¹¼èí±•¸¡¥Ñ•µÌ¥ôÍ­ÉåÁÑ½Ü€¹Í ˆ¤)¥˜}}¹…µ•}|€ôô€‰}}µ…¥¹}|ˆè(€€€…ÁÀ€ôEÁÁ±¥…Ñ¥½¸¡ÍåÌ¹…ÉØ¤(€€€İ¥¸€ôÕÉ…MÑÕ‘¥½% ¤(€€€İ¥¸¹Í¡½Ü ¤(€€€ÍåÌ¹•á¥Ğ¡…ÁÀ¹•á•Œ ¤¤