import os, json
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QApplication
from PySide6.QtCore import QTimer, QUrl
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage, QWebEngineSettings

class CustomChatPane(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.cfg_path = os.path.expanduser("~/.aurastudio/chat_url.json")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(2, 2, 2, 2)
        bar = QHBoxLayout()
        self.url_edit = QLineEdit(self._load_url(prefer_last=True))
        go_btn = QPushButton("Idź")
        resume_btn = QPushButton("Ostatni Czat")
        home_btn = QPushButton("Start")
        save_btn = QPushButton("Zapisz Start")
        copy_sel_btn = QPushButton("Kopiuj z Czatu")

        go_btn.clicked.connect(lambda: self.web.setUrl(QUrl(self.url_edit.text().strip())))
        resume_btn.clicked.connect(self.resume_last_chat)
        home_btn.clicked.connect(lambda: self.web.setUrl(QUrl(self._load_url(prefer_last=False))))
        save_btn.clicked.connect(self._save_home_url)
        copy_sel_btn.clicked.connect(self.copy_selected_to_clipboard)

        bar.addWidget(self.url_edit, 1)
        bar.addWidget(go_btn)
        bar.addWidget(resume_btn)
        bar.addWidget(home_btn)
        bar.addWidget(save_btn)
        bar.addWidget(copy_sel_btn)
        lay.addLayout(bar)

        self.prof = QWebEngineProfile("AuraStudioProfile", self)
        self.prof.setPersistentStoragePath(os.path.expanduser("~/.aurastudio/webprofile"))
        self.web = QWebEngineView()
        self.page = QWebEnginePage(self.prof, self.web)
        self.web.setPage(self.page)

        st = self.web.settings()
        st.setAttribute(QWebEngineSettings.JavascriptCanAccessClipboard, True)
        st.setAttribute(QWebEngineSettings.JavascriptCanPaste, True)
        st.setAttribute(QWebEngineSettings.FocusOnNavigationEnabled, True)
        self.page.featurePermissionRequested.connect(self._on_perm)

        self.web.urlChanged.connect(self._on_url_changed)
        self.web.setUrl(QUrl(self.url_edit.text()))
        lay.addWidget(self.web, 1)

    def _on_perm(self, url, feat):
        self.page.setFeaturePermission(url, feat, QWebEnginePage.PermissionPolicy.PermissionGrantedByUser)

    def _on_url_changed(self, u):
        url_str = u.toString()
        self.url_edit.setText(url_str)
        if url_str.startswith("http") and len(u.path().strip("/")) > 3:
            data = self._read_cfg()
            data["last_url"] = url_str
            self._write_cfg(data)

    def resume_last_chat(self):
        last = self._load_url(prefer_last=True)
        if last:
            self.web.setUrl(QUrl(last))

    def copy_selected_to_clipboard(self):
        sel = self.web.selectedText()
        if sel:
            QApplication.clipboard().setText(sel)

    def paste_text_into_chat(self, txt):
        if not txt: return
        QApplication.clipboard().setText(txt)
        self.web.setFocus()
        js = "(() => { for (const s of ['rich-textarea [contenteditable=\"true\"]', 'div[contenteditable=\"true\"][role=\"textbox\"]', 'textarea', '[contenteditable=\"true\"]']) { const el = [...document.querySelectorAll(s)].reverse().find(e => e.offsetParent !== null); if (el) { el.click(); el.focus(); return true; } } return false; })()"
        self.web.page().runJavaScript(js, lambda _: QTimer.singleShot(60, lambda: self.web.triggerPageAction(QWebEnginePage.Paste)))

    def get_last_turn_commands(self, cb):
        sel = self.web.selectedText().strip()
        if sel: cb(sel); return
        js = """(() => {
            const turns = [...document.querySelectorAll('model-response, [data-message-author-role="model"], [data-message-author-role="assistant"], .model-response-text')];
            const root = turns.length ? turns[turns.length - 1] : document.body;
            const codes = [...root.querySelectorAll('pre code, pre')]
                .filter(el => !el.closest('pre') || el.tagName === 'CODE')
                .map(el => el.innerText.trim())
                .filter(t => t && !t.includes('<<<AURA_FILE'));
            return [...new Set(codes)].join('\n');
        })()"""
        self.web.page().runJavaScript(js, lambda res: cb((res or "").strip()))

    def cleanup(self):
        self.web.setPage(None)
        self.page.deleteLater()

    def _read_cfg(self):
        if os.path.exists(self.cfg_path):
            try:
                with open(self.cfg_path, "r", encoding="utf-8") as fp:
                    return json.load(fp)
            except Exception:
                return {}
        return {}

    def _write_cfg(self, data):
        os.makedirs(os.path.dirname(self.cfg_path), exist_ok=True)
        with open(self.cfg_path, "w", encoding="utf-8") as fp:
            json.dump(data, fp, indent=2)

    def _load_url(self, prefer_last=True):
        data = self._read_cfg()
        if prefer_last and data.get("last_url"):
            return data["last_url"]
        return data.get("url", "https://gemini.google.com/app")

    def _save_home_url(self):
        data = self._read_cfg()
        data["url"] = self.url_edit.text().strip()
        self._write_cfg(data)
