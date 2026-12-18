import os, re
from PySide6.QtWidgets import QApplication, QFileDialog
from core.ai_bridge import AIBridge

class WebChatBridge:
    TERM_BUFFER_PATH = "/tmp/aura_patch.txt"

    def __init__(self, web_view, get_pdir_fn, on_done_fn):
        self.web = web_view
        self.get_pdir = get_pdir_fn
        self.on_done = on_done_fn
        self.ide_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    def pull_from_chat(self):
        selected = self.web.selectedText() if (self.web and hasattr(self.web, "selectedText")) else ""
        if "<<<AURA_FILE" in selected:
            self._parse_and_save(selected, take_last_only=False)
            return

        clip = QApplication.clipboard().text() or ""
        if "<<<AURA_FILE" in clip:
            self._parse_and_save(clip, take_last_only=False)
            return

        if os.path.isfile(self.TERM_BUFFER_PATH):
            try:
                with open(self.TERM_BUFFER_PATH, "r", encoding="utf-8", errors="ignore") as fp:
                    term_txt = fp.read()
                if "<<<AURA_FILE" in term_txt:
                    self._parse_and_save(term_txt, take_last_only=False)
                    os.remove(self.TERM_BUFFER_PATH)
                    return
            except OSError as e:
                self.on_done(False, f"Błąd odczytu bufora: {e}")
                return

        if self.web and hasattr(self.web, "page"):
            js = "Array.from(document.querySelectorAll('pre,code')).map(e=>e.innerText).filter(t=>t.includes('<<<AURA_FILE')).join('\n')"
            self.web.page().runJavaScript(js, self._on_js_blocks)
        else:
            self._open_file_dialog()

    pull_from_clipboard = pull_from_chat

    def _on_js_blocks(self, js_txt):
        if js_txt and "<<<AURA_FILE" in js_txt:
            self._parse_and_save(js_txt, take_last_only=True)
        else:
            self.web.page().toPlainText(self._on_page_text)

    def _on_page_text(self, page_txt):
        if page_txt and "<<<AURA_FILE" in page_txt:
            self._parse_and_save(page_txt, take_last_only=True)
        else:
            self._open_file_dialog()

    def _open_file_dialog(self):
        start_dir = os.path.expanduser("~/Pobrane")
        if not os.path.isdir(start_dir):
            start_dir = os.path.expanduser("~")
        path, _ = QFileDialog.getOpenFileName(None, "Wybierz pobrany plik/patch", start_dir)
        if path:
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as fp:
                    self._parse_and_save(fp.read(), take_last_only=False)
            except OSError as e:
                self.on_done(False, f"Błąd odczytu pliku: {e}")

    @staticmethod
    def _clean_code(code):
        code = code.replace("\xa0", " ").replace("\u200b", "")
        fence = chr(96) * 3
        lines = code.strip("\r\n").splitlines()
        if lines and lines[0].lstrip().startswith(fence):
            lines = lines[1:]
        if lines and lines[-1].strip() == fence:
            lines = lines[:-1]
        nl = chr(10)
        return nl.join(lines) + (nl if lines else "")

    def _resolve_target_dir(self, rel, default_pdir):
        clean_rel = rel.lstrip("/\\")
        ide_candidate = os.path.join(self.ide_dir, clean_rel)
        proj_candidate = os.path.join(default_pdir, clean_rel)
        if os.path.exists(ide_candidate) and not os.path.exists(proj_candidate):
            return self.ide_dir
        return default_pdir

    def _parse_and_save(self, txt, take_last_only=False):
        pdir = self.get_pdir() if callable(self.get_pdir) else self.get_pdir
        if not pdir or not os.path.isdir(pdir):
            pdir = self.ide_dir

        txt = txt.replace("\xa0", " ").replace("\u200b", "")
        matches = re.findall(r'<<<AURA_FILE\s+path=["“”]([^"“”]+)["“”]>>>\s*\n?(.*?)<<<END_FILE>>>', txt, re.S)
        if not matches:
            self.on_done(False, "Brak znacznika <<<AURA_FILE>>> w czacie ani w schowku.")
            return

        if take_last_only:
            matches = [matches[-1]]

        results, all_ok = [], True
        for rel, raw_code in matches:
            target_dir = self._resolve_target_dir(rel, pdir)
            ok, msg = AIBridge(target_dir).write_clean_file(rel, self._clean_code(raw_code))
            if not ok:
                all_ok = False
            results.append(f"[{os.path.basename(target_dir)}] {rel}: {msg}")
        self.on_done(all_ok, chr(10).join(results))
