import os, re, subprocess
from datetime import datetime
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit, QTextBrowser, QListWidget, QSplitter, QInputDialog, QMessageBox, QButtonGroup)
from core.milestones import load_ms

class GitHubDocsManager:
    def suggest_next_version(self, project_dir):
        cl = os.path.join(project_dir, "CHANGELOG.md")
        if os.path.exists(cl):
            m = re.search(r"##\s*\[v?(\d+)\.(\d+)\.(\d+)\]", open(cl, encoding="utf-8", errors="ignore").read())
            if m: return f"v{m.group(1)}.{m.group(2)}.{int(m.group(3)) + 1}"
        res = subprocess.run(["git", "tag", "--sort=-v:refname"], cwd=project_dir, capture_output=True, text=True)
        for ln in res.stdout.splitlines():
            m = re.match(r"^v?(\d+)\.(\d+)\.(\d+)$", ln.strip())
            if m: return f"v{m.group(1)}.{m.group(2)}.{int(m.group(3)) + 1}"
        return "v1.0.0"

    def get_progress_summary(self, project_dir):
        return self.summarize_recent_commits(project_dir)

    def summarize_recent_commits(self, project_dir, count=12):
        res = subprocess.run(["git", "log", "-n", str(count), "--oneline"], cwd=project_dir, capture_output=True, text=True)
        lines = [f"- {l.split(' ', 1)[1]}" for l in res.stdout.splitlines() if " " in l]
        return "\n".join(lines) if lines else "- Brak nowych zmian w repozytorium"

    def append_changelog(self, project_dir, version, notes_pl, notes_en, push=True):
        today = datetime.now().strftime("%Y-%m-%d")
        commits = self.summarize_recent_commits(project_dir)
        for fname, title, notes in [("CHANGELOG.md", "# Changelog", notes_pl or commits), ("CHANGELOG_EN.md", "# Changelog (EN)", notes_en or commits)]:
            path = os.path.join(project_dir, fname)
            old = open(path, "r", encoding="utf-8", errors="ignore").read() if os.path.exists(path) else ""
            body = old[len(title):].lstrip("\r\n") if old.startswith(title) else old.lstrip("\r\n")
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"{title}\n\n## [{version}] - {today}\n\n{notes.strip()}\n\n{body}".rstrip() + "\n")
        self._git_sync_docs(project_dir, ["CHANGELOG.md", "CHANGELOG_EN.md"], f"Docs: CHANGELOG {version}", push)
        return True, f"Zapisano CHANGELOG PL+EN ({version}) i wypchnieto na GitHub!"

    def sync_readme_roadmap(self, project_dir, project_name, push=True):
        fp, items = load_ms(project_dir)
        done = sum(1 for x in items if x["done"]); tot = len(items); pct = int((done / tot) * 100) if tot else 0
        lines = [f"- [{'x' if x['done'] else ' '}] {x['text']}" for x in items] or ["- [ ] Brak kamieni milowych"]
        block = f"<!-- AURA_STATUS_START -->\n## Status Projektu ({pct}% - {done}/{tot})\n\n" + "\n".join(lines) + "\n<!-- AURA_STATUS_END -->"
        readme = os.path.join(project_dir, "README.md")
        cur = open(readme, "r", encoding="utf-8", errors="ignore").read() if os.path.exists(readme) else f"# {project_name}\n\n"
        if "<!-- AURA_STATUS_START -->" in cur and "<!-- AURA_STATUS_END -->" in cur:
            new_txt = cur.split("<!-- AURA_STATUS_START -->")[0] + block + cur.split("<!-- AURA_STATUS_END -->")[1]
        else:
            new_txt = cur.rstrip() + "\n\n" + block + "\n"
        with open(readme, "w", encoding="utf-8") as f: f.write(new_txt)
        files = ["README.md"] + ([os.path.basename(fp)] if fp and os.path.basename(fp) != "README.md" else [])
        self._git_sync_docs(project_dir, files, f"Docs: Update README & Roadmap ({pct}%)", push)
        return True, f"Zaktualizowano README.md ({pct}% kamieni milowych) i wypchnieto!"

    def _git_sync_docs(self, pdir, files, msg, push):
        if not os.path.isdir(os.path.join(pdir, ".git")): return
        subprocess.run(["git", "add", "--"] + files, cwd=pdir, check=False)
        subprocess.run(["git", "commit", "-q", "-m", msg], cwd=pdir, check=False)
        if push: subprocess.Popen(["git", "push", "-q"], cwd=pdir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    def _switch_doc(self, mode):
        self._mode = mode
        self.reload()


    def reload(self):
        pdir = self.get_pdir()
        if not pdir or not os.path.isdir(pdir): return
        br = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=pdir, capture_output=True, text=True).stdout.strip() or "brak-git"
        st = subprocess.run(["git", "status", "-s"], cwd=pdir, capture_output=True, text=True).stdout.splitlines()
        self.status_lbl.setText(f"Repo: {os.path.basename(pdir)} | Gałąź: {br} | Zmiany: {len(st)}")
        self.b_save.setEnabled(self._mode != "GIT")
        self.view.setReadOnly(self._mode == "GIT")
        if self._mode == "WIKI":
            self._open_wiki(pdir); return
        self.wtoc.hide()
        if self._mode == "GIT":
            diff_txt = "\n".join(st) if st else "Brak niezatwierdzonych zmian."
            self.view.setPlainText(f"=== STATUS PLIKÓW ===\n{diff_txt}\n\n=== OSTATNIE COMMITI ===\n{self.mgr.summarize_recent_commits(pdir, 15)}")
        else:
            fp = os.path.join(pdir, self._mode)
            self.view.setPlainText(open(fp, encoding="utf-8", errors="ignore").read() if os.path.isfile(fp) else f"# {self._mode}\n")

    def commit_and_push(self):
        pdir = self.get_pdir(); msg = self.commit_inp.text().strip()
        if not pdir or not msg: return
        subprocess.run(["git", "add", "-A"], cwd=pdir, check=False)
        subprocess.run(["git", "commit", "-m", msg], cwd=pdir, check=False)
        subprocess.Popen(["git", "push", "-q"], cwd=pdir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.commit_inp.clear(); self.reload()
        QMessageBox.information(self, "GitHub", f"Wysłano commit: {msg}")

    def save_doc(self):
        pdir = self.get_pdir()
        if not pdir or self._mode == "GIT": return
        with open(os.path.join(pdir, self._mode), "w", encoding="utf-8") as f: f.write(self.view.toPlainText())
        self.mgr._git_sync_docs(pdir, [self._mode], f"Docs: Edit {self._mode}", True)
        self.reload(); QMessageBox.information(self, "GitHub Docs", f"Zapisano i wypchnięto {self._mode}!")

    def gen_changelog(self):
        pdir = self.get_pdir()
        if not pdir: return
        nxt = self.mgr.suggest_next_version(pdir)
        ver, ok = QInputDialog.getText(self, "Wersja", "Numer wersji (wykryto automatycznie):", text=nxt)
        if ok and ver.strip():
            notes = self.mgr.summarize_recent_commits(pdir, 10)
            _, msg = self.mgr.append_changelog(pdir, ver.strip(), notes, notes)
            self.reload(); QMessageBox.information(self, "CHANGELOG", msg)

    def sync_roadmap(self):
        pdir = self.get_pdir()
        if not pdir: return
        _, msg = self.mgr.sync_readme_roadmap(pdir, self.get_pname())
        self.reload(); QMessageBox.information(self, "README & ROADMAP", msg)

class GitHubPane(QWidget):
    def __init__(self, get_pdir_fn, get_pname_fn, parent=None):
        super().__init__(parent)
        self.get_pdir, self.get_pname = get_pdir_fn, get_pname_fn
        self.mgr = GitHubDocsManager(); self._mode = "WIKI"
        lay = QVBoxLayout(self); lay.setContentsMargins(6, 6, 6, 6); lay.setSpacing(6)
        hdr = QHBoxLayout()
        self.status_lbl = QLabel("Repo: —"); self.status_lbl.setStyleSheet("color:#38bdf8;font-weight:bold;font-size:12px;")
        b_ref = QPushButton("Odśwież"); b_ref.clicked.connect(self.reload)
        hdr.addWidget(self.status_lbl, 1); hdr.addWidget(b_ref); lay.addLayout(hdr)
        crow = QHBoxLayout()
        self.commit_inp = QLineEdit(); self.commit_inp.setPlaceholderText("Opis zmian do Commit & Push (Enter)...")
        self.commit_inp.returnPressed.connect(self.commit_and_push)
        b_push = QPushButton("Commit & Push"); b_push.clicked.connect(self.commit_and_push)
        crow.addWidget(self.commit_inp, 1); crow.addWidget(b_push); lay.addLayout(crow)
        tabs = QHBoxLayout(); self.grp = QButtonGroup(self)
        for m in ("WIKI", "GIT", "README.md", "ROADMAP.md", "CHANGELOG.md"):
            b = QPushButton(m); b.setCheckable(True); b.setChecked(m == "WIKI")
            b.clicked.connect(lambda _, x=m: self._switch_doc(x))
            self.grp.addButton(b); tabs.addWidget(b)
        lay.addLayout(tabs)
        self.wbar = QHBoxLayout(); self._hist = []
        b_bk = QPushButton("Wstecz"); b_bk.clicked.connect(self._wiki_back)
        b_hm = QPushButton("Start"); b_hm.clicked.connect(lambda: self._open_wiki(self.get_pdir(), "Home.md"))
        b_rb = QPushButton("Odśwież Wiki"); b_rb.clicked.connect(self._rebuild_wiki)
        self.wsearch = QLineEdit(); self.wsearch.setPlaceholderText("Szukaj funkcji, rejestru, pliku w Wiki...")
        self.wsearch.textChanged.connect(self._wiki_search)
        for w in (b_bk, b_hm, self.wsearch, b_rb): self.wbar.addWidget(w)
        lay.addLayout(self.wbar)
        self.wsplit = QSplitter(); self.wtoc = QListWidget(); self.wtoc.setMaximumWidth(175)
        self.wtoc.setStyleSheet("background:#081022;color:#93c5fd;border:1px solid #1e293b;font-size:12px;")
        self.wtoc.currentTextChanged.connect(lambda t: self._open_wiki(self.get_pdir(), t) if t else None)
        self.view = QTextBrowser(); self.view.document().setDefaultStyleSheet("a{color:#38bdf8;text-decoration:underline;font-weight:bold}table{border-collapse:collapse}th,td{border:1px solid #1e293b;padding:4px}"); self.view.setStyleSheet("background:#060b19;color:#e2e8f0;border:1px solid #1e293b;font-size:13px;padding:8px;")
        self.wsplit.addWidget(self.wtoc); self.wsplit.addWidget(self.view); self.wsplit.setSizes([155, 520])
        lay.addWidget(self.wsplit, 1)
        act = QHBoxLayout()
        self.b_save = QPushButton("Zapisz Plik + Push"); self.b_save.clicked.connect(self.save_doc)
        b_cl = QPushButton("Nowy CHANGELOG (PL+EN)"); b_cl.clicked.connect(self.gen_changelog)
        b_rm = QPushButton("Sync README & ROADMAP"); b_rm.clicked.connect(self.sync_roadmap)
        act.addWidget(self.b_save); act.addWidget(b_cl); act.addWidget(b_rm); lay.addLayout(act)
    def _switch_doc(self, mode):
        self._mode = mode; self.reload()


    def _open_wiki(self, pdir, page="Home.md"):
        from core.wiki_engine import build_project_wiki
        wdir = os.path.join(pdir, "docs", "wiki")
        if not os.path.isfile(os.path.join(wdir, "Home.md")): build_project_wiki(pdir)
        fp = os.path.join(wdir, page)
        self.view.setSearchPaths([wdir])
        self.view.setOpenLinks(False)
        try: self.view.anchorClicked.disconnect()
        except Exception: pass
        self.view.anchorClicked.connect(lambda u: self._open_wiki(pdir, ((u.toString() if u.scheme() == "code" else u.toString().split("/")[-1]) if u.scheme() == "code" else (u.fileName() or u.toString()))))
        self.view.setMarkdown(open(fp, encoding="utf-8", errors="ignore").read() if os.path.isfile(fp) else "# Brak Wiki")

    def reload(self):
        pdir = self.get_pdir()
        if not pdir or not os.path.isdir(pdir): return
        br = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=pdir, capture_output=True, text=True).stdout.strip() or "brak-git"
        st = subprocess.run(["git", "status", "-s"], cwd=pdir, capture_output=True, text=True).stdout.splitlines()
        self.status_lbl.setText(f"Repo: {os.path.basename(pdir)} | Gałąź: {br} | Zmiany: {len(st)}")
        self.b_save.setEnabled(self._mode != "GIT"); self.view.setReadOnly(self._mode == "GIT")
        if self._mode == "WIKI":
            self._open_wiki(pdir); return
        if self._mode == "GIT":
            diff_txt = "\n".join(st) if st else "Brak niezatwierdzonych zmian."
            self.view.setPlainText(f"=== STATUS PLIKÓW ===\n{diff_txt}\n\n=== OSTATNIE COMMITI ===\n{self.mgr.summarize_recent_commits(pdir, 15)}")
        else:
            fp = os.path.join(pdir, self._mode)
            self.view.setPlainText(open(fp, encoding="utf-8", errors="ignore").read() if os.path.isfile(fp) else f"# {self._mode}\n")

    def commit_and_push(self):
        pdir = self.get_pdir(); msg = self.commit_inp.text().strip()
        if not pdir or not msg: return
        subprocess.run(["git", "add", "-A"], cwd=pdir, check=False); subprocess.run(["git", "commit", "-m", msg], cwd=pdir, check=False)
        subprocess.Popen(["git", "push", "-q"], cwd=pdir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.commit_inp.clear(); self.reload(); QMessageBox.information(self, "GitHub", f"Wysłano commit: {msg}")

    def save_doc(self):
        pdir = self.get_pdir()
        if not pdir or self._mode == "GIT": return
        with open(os.path.join(pdir, self._mode), "w", encoding="utf-8") as f: f.write(self.view.toPlainText())
        self.mgr._git_sync_docs(pdir, [self._mode], f"Docs: Edit {self._mode}", True); self.reload(); QMessageBox.information(self, "GitHub Docs", f"Zapisano i wypchnięto {self._mode}!")

    def gen_changelog(self):
        pdir = self.get_pdir()
        if not pdir: return
        nxt = self.mgr.suggest_next_version(pdir)
        ver, ok = QInputDialog.getText(self, "Wersja", "Numer wersji (wykryto automatycznie):", text=nxt)
        if ok and ver.strip():
            notes = self.mgr.summarize_recent_commits(pdir, 10)
            _, msg = self.mgr.append_changelog(pdir, ver.strip(), notes, notes)
            self.reload(); QMessageBox.information(self, "CHANGELOG", msg)

    def sync_roadmap(self):
        pdir = self.get_pdir()
        if not pdir: return
        _, msg = self.mgr.sync_readme_roadmap(pdir, self.get_pname())
        self.reload(); QMessageBox.information(self, "README & ROADMAP", msg)
    def _open_wiki(self, pdir, page="Home.md", push_h=True):
        if not pdir: return
        self.wtoc.show()
        from core.wiki_engine import build_project_wiki
        wdir = os.path.join(pdir, "docs", "wiki")
        if not os.path.isfile(os.path.join(wdir, "Home.md")): build_project_wiki(pdir)
        self.wtoc.blockSignals(True); self.wtoc.clear()
        self.wtoc.addItems(sorted(f for f in os.listdir(wdir) if f.endswith(".md")))
        self.wtoc.blockSignals(False)
        if page.startswith("code://"):
            rel, ln = page[7:].rsplit(":", 1); ln = int(ln)
            ls = open(os.path.join(pdir, rel), encoding="utf-8", errors="ignore").splitlines()
            snip = chr(10).join(f"{i+1}: {ls[i]}" for i in range(max(0, ln-12), min(len(ls), ln+20)))
            self.view.setMarkdown(f"[← Powrót do artykułu]({self._hist[-1] if self._hist else chr(72)+chr(111)+chr(109)+chr(101)+chr(46)+chr(109)+chr(100)})\n\n### `{rel}` (linia {ln})\n\n```asm\n" + snip + "\n```"); return
        if push_h and (not self._hist or self._hist[-1] != page): self._hist.append(page)
        fp = os.path.join(wdir, page)
        self.view.setSearchPaths([wdir]); self.view.setOpenLinks(False); self.view.setOpenExternalLinks(False)
        from PySide6.QtCore import Qt as _Qt
        self.view.setTextInteractionFlags(_Qt.TextBrowserInteraction)
        try: self.view.anchorClicked.disconnect()
        except Exception: pass
        self.view.anchorClicked.connect(lambda u: self.view.scrollToAnchor(u.toString()[1:]) if u.toString().startswith("#") else self._open_wiki(pdir, u.toString()))
        self.view.setMarkdown(open(fp, encoding="utf-8", errors="ignore").read() if os.path.isfile(fp) else "# Brak Wiki")
    def _wiki_back(self):
        if len(self._hist) > 1: self._hist.pop(); self._open_wiki(self.get_pdir(), self._hist[-1], False)
    def _rebuild_wiki(self):
        from core.wiki_engine import build_project_wiki
        p = self.get_pdir()
        if p: build_project_wiki(p); self._open_wiki(p, "Home.md")
    def _wiki_search(self, q):
        from core.wiki_engine import search_wiki
        p = self.get_pdir()
        if p and len(q.strip()) >= 2: self.wtoc.show(); self.view.setMarkdown(search_wiki(p, q))
        elif p: self._open_wiki(p, "Home.md", False)

