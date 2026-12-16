import re, base64
from core.ai_bridge import AIBridge

class WebChatBridge:
    def __init__(self, web_view, get_pdir_fn, on_done_fn):
        self.web, self.get_pdir, self.on_done = web_view, get_pdir_fn, on_done_fn

    def pull_from_chat(self):
        self.web.page().runJavaScript("document.body.innerText", self._handle)

    def _handle(self, txt):
        if not txt:
            self.on_done(False, "Brak tresci strony")
            return
        m = re.findall(r'<<<AURA_B64\s+path="([^"]+)">>>\s*([A-Za-z0-9+/=\s]+?)<<<END_B64>>>', txt, re.S)
        if not m:
            self.on_done(False, "Brak pakietu <<<AURA_B64>>> w czacie")
            return
        rel, b64 = m[-1]
        code = base64.b64decode("".join(b64.split())).decode("utf-8")
        ok, msg = AIBridge(self.get_pdir()).write_clean_file(rel, code)
        self.on_done(ok, msg)
