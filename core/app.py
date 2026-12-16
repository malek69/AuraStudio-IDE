import sys, os, subprocess
from PySide6.QtWidgets import (QApplication, QMainWindow, QSplitter, QWidget, QVBoxLayout,
                           QHBoxLayout, QPushButton, QComboBox, QTabWidget, QTextEdit, QLabel)
from PySide6.QtCore import QUrl, Qt
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage

class AuraStudioIDE(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AuraStudio-IDE v0.1 - THEA1200 & Amiga ADA Studio")
        self.resize(1600, 950)
        self.setStyleSheet("Q1¨§Window, QWidget { background: #111520; color: #e0e6ed; font-family: sans-serif; } QPushButton { background: #1e292b; border: 1px solid #334155; padding: 8px 12px; border-radius: 6px; } QPushButton:hover { background: #2563eb; }")

        splitter = QSplitter(Qt.Horizontal)

        # Lewa strona: Wbudowany Czat AI (bez bledow wl-copy)
        profile = QWebEngineProfile("AuraStudioProfile", self)
        profile.setPersistentStoragePath(os.path.expanduser("~/.aurastudio/webprofile"))
        self.web = QWebEngineView()
        self.web.setPage(QWebEnginePage(profile, self.web))
        self.web.setUrl(QUrl("https://gemini.google.com"))
        splitter.addWidget(self.web)

        # Prawa strona: Panel Modulow i Steriwania GRA
        right_panel = QWidget()
        rayout = QVBoxLayout(right_panel)

        top_bar = QHBoxLayout()
        self.project_box = QComboBox()
        self.project_box.addItems(["Astral Frontier: Solaris", "Aura3D Engine", "Vector Engine", "Gra 2 (Vector)"])
        top_bar.addWidget(QLabel("Projekt:"))
        top_bar.addWidget(self.project_box, 1)
        rayout.addLayout(top_bar)

        tabs = QTabWidget()
        self.roadmap_view = QTextEdit()
        self.roadmap_view.setReadOnly(True)
        self.load_roadmap()
        tabs.addTab(self.roadmap_view, "Roadmapa")
        tabs.addTab(QLabel("Warsztat 3D & Tekstury ADA (Faza 3)"), "3D Studio")
        tabs.addTab(QLabel("Telemetria FS-UAE / WinUAE Linux (Faza 2)"), "Emulator & Hud")
        rayout.addWidget(tabs)

        btn_bar = QHBoxLayout()
        test_btn = QPushButton("Uruchom Emulator")
        usb_btn = QPushButton("Zgraj na THEA1200 USB")
        undo_btn = QPushButton("Cofnij Zmiane (Git)")
        btn_bar.addWidget(test_btn)
        btn_bar.addWidget(usb_btn)
        btn_bar.addWidget(undo_btn)
        rayout.addLayout(btn_bar)

        splitter.addWidget(right_panel)
        splitter.setSizes([850, 750])
        self.setCentralWidget(splitter)

    def load_roadmap(self):
        path = os.path.join(os.path.dirname(__file__), "..", "ROADMAP.md")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                self.roadmap_view.setPlainText(f.read())

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = AuraStudioIDE()
    win.show()
    sys.exit(app.exec())
