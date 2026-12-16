import os, json
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton
from PySide6.QtCore import QUrl
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage

class CustomChatPane(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.cfg_path = os.path.expanduser("~/.aurastudio/chat_url.json")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(2, 2, 2, 2)
        bar = QHBoxLayout()
        self.url_edit = QLineEdit(self._load_url())
        go_btn = QPushButton("Idz")
        save_btn = QPushButton("Zapisz Domyslny")
        go_btn.clicked.connect(lambda: self.web.setUrl(QUrl(self.url_edit.text().strip())))
        save_btn.clicked.connect(self._save_url)
        bar.addWidget(self.url_edit, 1)
        bar.addWidget(go_btn)
        bar.addWidget(save_btn)
        lay.addLayout(bar)
        self.prof = QWebEngineProfile("AuraStudioProfile", self)
        self.prof.setPersistentStoragePath(os.path.expanduser("~/.aurastudio/webprofile"))
        self.web = QWebEngineView()
        self.page = QWebEnginePage(self.prof, self.web)
        self.web.setPage(self.page)
        self.web.urlChanged.connect(lambda u: self.url_edit.setText(u.toString()))
        self.web.setUrl(QUrl(self.url_edit.text()))
        lay.addWidget(self.web, 1)

    def cleanup(self):
        self.web.setPage(None)
        self.page.deleteLater()

    def _load_url(self):
        if os.path.exists(self.cfg_path):
            return json.load(open(self.cfg_path)).get("url", "https://google.com")
        return "https://google.com"

    def _save_url(self):
        os.makedirs(os.path.dirname(self.cfg_path), exist_ok=True)
        json.dump({"url": self.url_edit.text().strip()}, open(self.cfg_path, "w"))
