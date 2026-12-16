import os, re
from PySide6.QtWidgets import QApplication, QFileDialog
from core.ai_bridge import AIBridge

class WebChatBridge:
    def __init__(self, web_view, get_pdir_fn, on_done_fn):
        self.web, self.get_pdir, self.on_done = web_view, get_pdir_fn, on_done_fn

    def pull_from_chat(self):
        clip = QApplication.clipboard().text() or ""
        if "<<<AURA_FILE" in clip:
            self._parse_and_save(clip)
        else:
            path, _ = QFileDialog.getOpenFileName(None, "Wybierz pobrany plik/patch", os.path.expanduser("~/Pobrane"))
            if path:
                txt = open(path, "r", encoding="utf-8", errors="ignore").read()
                self._parse_and_save(txt)

    def _parse_and_save(self, txt):
        m = re.findall(r'<<<AURA_FILE\s+path="([^"]+)">>>\s*\n?(.*?)<<<END_FILE>>>', txt, re.S)
        if not m:
            self.on_done(False, "Brak znacznika <<<AURA_FILE path=\"...\">>> w schowku lub pliku.")
            return
        rel, code = m[-1]
        ok, msg = AIBridge(self.get_pdir()).write_clean_file(rel, code)
        self.on_done(ok, msg)
