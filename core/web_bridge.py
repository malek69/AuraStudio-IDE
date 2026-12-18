import os
import re
from PySide6.QtWidgets import QApplication
from core.ai_bridge import AIBridge

class WebChatBridge:
    DIGNORE = {"sciezza/plik.py", "sciezka/plik.py"}

    def __init__(self, web_view, get_pdir, on_done):
        self.web = web_view
        self.ide_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        self.get_pdir = get_pdir
        self.on_done = on_done

    def _clean_code(self, code):
        code = code.replace("\ufeff", "").replace("\xa0", " ").replace("\u200b", "")
        lines = code.strip("\r\n").splitlines()
        if lines and lines[0].lstrip().startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        return "\n".join(lines) + ("\n" if lines else "")

    def _resolve_target_dir(self, rel, default_pdir):
        clean_rel = rel.lstrip("/\\")
        if os.path.exists(os.path.join(self.ide_dir, clean_rel)) and not os.path.exists(os.path.join(default_pdir, clean_rel)):
            return self.ide_dir
        return default_pdir

    def pull_from_chat(self, take_last_only=False):
        self.apply_from_chat(take_last_only)

    def apply_from_chat(self, take_last_only=False):
        sel = self.web.selectedText() if self.web else ""
        if sel and "<<<AURA_FILE" in sel:
            self._parse_and_save(sel, take_last_only)
            return
        if self.web and self.web.page():
            self.web.page().toPlainText(lambda txt: self._on_page_text(txt, take_last_only))
        else:
            self._parse_and_save(QApplication.clipboard().text() or "", take_last_only)

    def _on_page_text(self, txt, take_last_only):
        if txt and "<<<AURA_FILE" in txt:
            self._parse_and_save(txt, take_last_only)
        else:
            self._parse_and_save(QApplication.clipboard().text() or "", take_last_only)

    def _parse_and_save(self, txt, take_last_only=False):
        pdir = self.get_pdir() if callable(self.get_pdir) else self.get_pdir
        if not pdir or not os.path.isdir(pdir):
            pdir = self.ide_dir
        txt = (txt or "").replace("\ufeff", "").replace("\xa0", " ").replace("\u200b", "")
        matches = re.findall(r'<<<AURA_FILE\s+path=["“”]([^"“”]+)["“”]>>>\s*\n?(.*?)<<<END_FILE>>>', txt, re.S)
        matches = [(r, c) for r, c in matches if r.strip() not in self.DIGNORE]
        if not matches:
            self.on_done(False, "Brak znacznika <<<AURA_FILE>>> w czacie ani w schowku.")
            return
        if take_last_only:
            matches = [matches[-1]]
        dedup = {}
        for rel, raw_code in matches:
            tdir = self._resolve_target_dir(rel, pdir)
            key = (tdir, os.path.normpath(rel.lstrip("/\\")))
            if key in dedup:
                del dedup[key]
            dedup[key] = (tdir, rel.strip(), raw_code)
        skipped = len(matches) - len(dedup)
        results, all_ok, touched = [], True, set()
        for tdir, rel, raw_code in dedup.values():
            ok, msg = AIBridge(tdir).write_clean_file(rel, self._clean_code(raw_code), auto_push=False)
            if ok:
                touched.add(tdir)
            else:
                all_ok = False
            results.append(f"[{os.path.basename(tdir)}] {rel}: {msg}")
        for d in touched:
            AIBridge(d).sync_remote()
        if skipped:
            results.append(f"(Pominięto {skipped} starszych duplikatów z historii czatu)")
        self.on_done(all_ok, "\n".join(results))
