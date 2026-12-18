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
        self.web.titleChanged.connect(self._on_title_copy)
        self.web.loadFinished.connect(self._inject_copy_fix)
        self.web.setUrl(QUrl(self.url_edit.text()))
        lay.addWidget(self.web, 1)

    def _on_perm(self, url, feat):
        self.page.setFeaturePermission(url, feat, QWebEnginePage.PermissionPolicy.PermissionGrantedByUser)

    def _on_title_copy(self, t):
        if t and t.startswith("AURA_COPY_B64:"):
            import base64
            try: QApplication.clipboard().setText(base64.b64decode(t[14:]).decode("utf-8"))
            except Exception: pass

    def _inject_copy_fix(self, ok):
        if not ok: return
        js = """if (!window._auraCopyHook) { window._auraCopyHook = true;
            document.addEventListener("click", e => {
                const b = e.target.closest("button");
                if (!b) return;
                const lb = ((b.getAttribute("aria-label")||"") + " " + (b.title||"") + " " + b.innerText).toLowerCase();
                if (!lb.includes("kopiuj") && !lb.includes("copy")) return;
                const box = b.closest("code-block, .code-block, pre") || b.parentElement?.parentElement;
                const pre = box ? (box.tagName === "PRE" ? box : box.querySelector("pre")) : null;
                if (pre) {
                    const txt = (pre.querySelector("code") || pre).innerText;
                    document.title = "AURA_COPY_B64:" + btoa(unescape(encodeURIComponent(txt)));
                }
            }, true);
        }"""
        self.web.page().runJavaScript(js)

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
        def _on_txt(txt):
            from PySide6.QtWidgets import QDialog, QVBoxLayout, QCheckBox, QPushButton, QLabel
            t = (txt or "").replace("\xa0", " ")
            blks = []
            for seg in t.split("Użyj kodu z rozwagą")[:-1][-5:]:
                ls = [l for l in seg.splitlines() if l.strip() not in ("bash", "sh", "python", "Skopiuj kod do schowka")]
                cur = []
                for l in reversed(ls):
                    if l.startswith(("python3 ", "cd ", "mkdir ", "cat ", "source ", "git ", "make", "./")) or cur:
                        cur.append(l)
                        if l.startswith(("python3 ", "cd ", "mkdir ", "cat ", "source ", "git ", "make", "./")): break
                if cur: blks.append("\n".join(reversed(cur)))
            if not blks: cb((QApplication.clipboard().text() or "").strip()); return
            dlg = QDialog(self); dlg.setWindowTitle("Wybierz bloki do wykonania"); dlg.resize(560, 280)
            lay = QVBoxLayout(dlg); lay.addWidget(QLabel("Zaznacz czesci z odpowiedzi AI do uruchomienia:"))
            chks = []
            for i, b in enumerate(blks, 1):
                c = QCheckBox(f"[{i}] {b.splitlines()[0][:65]} ({len(b.splitlines())} lin.)")
                c.setChecked(i == len(blks) or len(b) > 45); c.setToolTip(b); lay.addWidget(c); chks.append((c, b))
            btn = QPushButton("Wykonaj zaznaczone"); btn.clicked.connect(dlg.accept); lay.addWidget(btn)
            if dlg.exec(): cb("\n".join(b for c, b in chks if c.isChecked()))
        self.web.page().toPlainText(_on_txt)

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
