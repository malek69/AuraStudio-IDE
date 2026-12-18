import os
import re
from core.ai_bridge import AIBridge

class WebChatBridge:
    def __init__(self, ide_dir, get_pdir, on_done):
        self.ide_dir = os.path.abspath(ide_dir)
        self.get_pdir = get_pdir
        self.on_done = on_done

    def _clean_code(self, code):
        code = code.replace("\ufeff", "").replace("\xa0", " ").replace("\u200b", "")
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
        txt = txt.replace("\ufeff", "").replace("\xa0", " ").replace("\u200b", "")
        matches = re.findall(r'<<<AURA_FILE\s+path=["“”]([^"“”]+)["“”]>>>\s*\n?(.*?)<<<END_FILE>>>', txt, re.S)
        if not matches:
            self.on_done(False, "Brak znacznika <<<AURA_FILE>>> w czacie ani w schowku.")
            return
        if take_last_only:
            matches = [matches[-1]]
        results, all_ok, touched_dirs = [], True, set()
        for rel, raw_code in matches:
            target_dir = self._resolve_target_dir(rel, pdir)
            ok, msg = AIBridge(target_dir).write_clean_file(rel, self._clean_code(raw_code), auto_push=False)
            if ok:
                touched_dirs.add(target_dir)
            else:
                all_ok = False
            results.append(f"[{os.path.basename(target_dir)}] {rel}: {msg}")
        for d in touched_dirs:
            AIBridge(d).sync_remote()
        self.on_done(all_ok, chr(10).join(results))
