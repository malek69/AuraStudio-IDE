import os, json, base64
from PySide6.QtCore import QUrl, QTimer
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QApplication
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
        self.url_edit.returnPressed.connect(lambda: self.web.setUrl(QUrl(self.url_edit.text().strip())))
        btns = [("↻", "Odśwież czat", lambda: self.web.reload()),
                ("⌂", "Nowy czat (Start)", self.start_new_chat),
                ("↩", "Ostatni zapisany czat", self.resume_last_chat), ("⚡", "Przyspiesz czat (ukryj stare wiadomości)", lambda: self.page.runJavaScript("document.querySelectorAll('user-query, model-response, .conversation-container').forEach((e,i,a)=>{if(i<a.length-6)e.style.display=\x27none\x27})"))]
        bar.addWidget(self.url_edit, 1)
        for lbl, tip, fn in btns:
            b = QPushButton(lbl); b.setToolTip(tip); b.setFixedWidth(36); b.setStyleSheet("padding:2px 4px;font-size:14px;font-weight:bold;"); b.clicked.connect(fn); bar.addWidget(b)
        lay.addLayout(bar)
        self.prof = QWebEngineProfile("AuraStudioProfile", self)
        self.prof.setPersistentStoragePath(os.path.expanduser("~/.aurastudio/webprofile"))
        self.prof.setHttpCacheType(QWebEngineProfile.HttpCacheType.MemoryHttpCache)
        self.prof.setHttpCacheMaximumSize(64 * 1024 * 1024)
        self.web = QWebEngineView()
        self.page = QWebEnginePage(self.prof, self.web)
        self.web.setPage(self.page)
        st = self.web.settings()
        for a in (QWebEngineSettings.JavascriptCanAccessClipboard, QWebEngineSettings.JavascriptCanPaste, QWebEngineSettings.FocusOnNavigationEnabled, QWebEngineSettings.LocalStorageEnabled):
            st.setAttribute(a, True)
        st.setAttribute(QWebEngineSettings.WebGLEnabled, False)
        self.page.featurePermissionRequested.connect(lambda u, f: self.page.setFeaturePermission(u, f, QWebEnginePage.PermissionPolicy.PermissionGrantedByUser))
        self.web.urlChanged.connect(self._on_url_changed)
        self.web.titleChanged.connect(self._on_title_copy)
        self.web.loadFinished.connect(self._inject_perf_and_copy)
        self.web.setUrl(QUrl(self.url_edit.text()))
        lay.addWidget(self.web, 1)
        

    def _on_title_copy(self, t):
        if t and t.startswith("AURA_COPY_B64:"):
            try: QApplication.clipboard().setText(base64.b64decode(t[14:]).decode("utf-8"))
            except Exception: pass

    def _inject_perf_and_copy(self, ok):
        if not ok: return
        js = """(() => {
            if (!document.getElementById("aura-perf-css")) {
                const st = document.createElement("style");
                st.id = "aura-perf-css";
                st.textContent = "*, *::before, *::after { backdrop-filter: none !important; scroll-behavior: auto !important; } user-query, model-response, [data-message-id], article, .conversation-container > div { content-visibility: auto; contain-intrinsic-size: 1px 360px; }";
                (document.head || document.documentElement).appendChild(st);
            }
            if (!window._auraCopyHook) {
                window._auraCopyHook = true;
                document.addEventListener("click", e => {
                    const b = e.target.closest("button");
                    if (!b) return;
                    const lb = ((b.getAttribute("aria-label")||"") + " " + (b.title||"") + " " + b.innerText).toLowerCase();
                    if (!lb.includes("kopiuj") && !lb.includes("copy")) return;
                    const box = b.closest("code-block, .code-block, pre") || b.parentElement?.parentElement;
                    const pre = box ? (box.tagName === "PRE" ? box : box.querySelector("pre")) : null;
                    if (pre) document.title = "AURA_COPY_B64:" + btoa(unescape(encodeURIComponent((pre.querySelector("code") || pre).innerText)));
                }, true);
            }
        })();"""
        self.web.page().runJavaScript(js)

    def _on_url_changed(self, u):
        url_str = u.toString()
        self.url_edit.setText(url_str)
        if url_str.startswith("http") and len(u.path().strip("/")) > 3:
            data = self._read_cfg(); data["last_url"] = url_str; self._write_cfg(data)

    def resume_last_chat(self):
        last = self._load_url(prefer_last=True)
        if last: self.web.setUrl(QUrl(last))

    def copy_selected_to_clipboard(self):
        sel = self.web.selectedText()
        if sel: QApplication.clipboard().setText(sel)

    def paste_text_into_chat(self, txt):
        if not txt: return
        QApplication.clipboard().setText(txt)
        self.web.setFocus()
        js = """(() => {
            for (const s of ["rich-textarea [contenteditable=\\"true\\"]", "div[contenteditable=\\"true\\"][role=\\"textbox\\"]", "textarea", "[contenteditable=\\"true\\"]"]) {
                const el = [...document.querySelectorAll(s)].reverse().find(e => e.offsetParent !== null);
                if (el) { el.focus(); return true; }
            }
            return false;
        })()"""
        self.web.page().runJavaScript(js, lambda ok: self.web.triggerPageAction(QWebEnginePage.WebAction.Paste) if ok else None)

    def cleanup(self):
        self.web.setPage(None); self.page.deleteLater()

    def _read_cfg(self):
        if os.path.exists(self.cfg_path):
            try:
                with open(self.cfg_path, "r", encoding="utf-8") as fp: return json.load(fp)
            except Exception: return {}
        return {}

    def _write_cfg(self, data):
        os.makedirs(os.path.dirname(self.cfg_path), exist_ok=True)
        with open(self.cfg_path, "w", encoding="utf-8") as fp: json.dump(data, fp, indent=2)

    def start_new_chat(self):
        base = "https://google.com"
        data = self._read_cfg()
        data["url"] = base
        data["last_url"] = base
        self._write_cfg(data)
        self.url_edit.setText(base)
        self.web.setUrl(QUrl(base))

    def _load_url(self, prefer_last=True):
        data = self._read_cfg()
        return data["last_url"] if (prefer_last and data.get("last_url")) else data.get("url", "https://google.com")

    def _save_home_url(self):
        data = self._read_cfg(); data["url"] = self.url_edit.text().strip(); self._write_cfg(data)

    def _auto_trim(self):
        self.prof.clearHttpCache()
        self.page.runJavaScript("document.querySelectorAll('user-query, model-response, .conversation-container').forEach((e,i,a)=>{if(i<a.length-8)e.style.display=\x27none\x27})")
