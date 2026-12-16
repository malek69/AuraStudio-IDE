import re, json
from core.ai_bridge import AIBridge

class WebChatBridge:
    def __init__(self, web_view, get_project_dir_fn, on_done_fn):
        self.web = web_view
        self.get_pdir = get_project_dir_fn
        self.on_done = on_done_fn

    def pull_from_chat(self):
        self.web.page().toPlainText(self._handle_text)

    def _handle_text(self, page_text):
        matches = re.findall(r"<<<AURA_PKG>>>\s*(\{.*?\})\s*<<<END_PKG>>>", page_text, re.S)
        if not matches:
            self.on_done(False, "Nie znaleziono nowego pakietu <<<AURA_PKG>>> w oknie czatu.")
            return
        pdir = self.get_pdir()
        if not pdir:
            self.on_done(False, "Brak aktywnego folderu projektu.")
            return
        ok, msg = AIBridge(pdir).process_packet(matches[-1])
        self.on_done(ok, msg)
