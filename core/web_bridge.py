import re, base64
from PySide6.QtWidgets import QApplication
from core.ai_bridge import AIBridge

class WebChatBridge:
    def __init__(self, web_view, get_pdir_fn, on_done_fn):
        self.web, self.get_pdir, self.on_done = web_view, get_pdir_fn, on_done_fn

    def pull_from_chat(self):
        if self.web:
            self.web.page().runJavaScript("document.body.innerText", self._from_web)
        else:
            self._handle(QApplication.clipboard().text() or "")

    def _from_web(self, page_txt):
        if page_txt and "<<<AURA_B64" in page_txt:
            self._handle(page_txt)
        else:
            self._handle(QApplication.clipboard().text() or "")

    def _handle(self, txt):
        m = re.findall(r'<<<AURA_B64\s+path="([^"]+)">>>\s*([A-Za-z0-9+/=\s]+?)<<<END_B64>>>', txt or "", re.S)
        if not m:
            self.on_done(False, "Brak pakietu <<<AURA_B64>>> w oknie czatu ani w schowku.")
            return
        rel, b64 = m[-1]
        code = base64.b64decode("".join(b64.split())).decode("utf-8")
        ok, msg = AIBridge(self.get_pdir()).write_clean_file(rel, code)
        self.on_done(ok, msg)
