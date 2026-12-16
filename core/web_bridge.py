import re
from core.ai_bridge import AIBridge

class WebChatBridge:
    def __init__(self, web_view, get_pdir_fn, on_done_fn):
        self.web, self.get_pdir, self.on_done = web_view, get_pdir_fn, on_done_fn

    def pull_from_chat(self):
        self.web.page().toPlainText(self._handle)

    def _handle(self, txt):
        m = re.findall(r"<<<AURA_FILE\s+(.*?)<<<END_FILE>>>", txt, re.S)
        if not m:
            self.on_done(False, "Brak pakietu <<<AURA_FILE>>> w czacie")
            return
        ok, msg = AIBridge(self.get_pdir()).process_packet(m[-1])
        self.on_done(ok, msg)
