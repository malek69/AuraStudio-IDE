import os, re, subprocess
from datetime import datetime
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit, QTextEdit, QInputDialog, QMessageBox, QButtonGroup)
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
        self.mgr = GitHubDocsManager(); self._mode = "GIT"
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
        for m in ("GIT", "README.md", "ROADMAP.md", "CHANGELOG.md"):
            b = QPushButton(m); b.setCheckable(True); b.setChecked(m == "GIT")
            b.clicked.connect(lambda _, x=m: self._switch_doc(x))
            self.grp.addButton(b); tabs.addWidget(b)
        lay.addLayout(tabs)
        self.view = QTextEdit(); self.view.setStyleSheet("background:#060b19;color:#e2e8f0;border:1px solid #1e293b;font-family:Monospace;font-size:12px;border-radius:6px;padding:6px;")
        lay.addWidget(self.view, 1)
        act = QHBoxLayout()
        self.b_save = QPushButton("Zapisz Plik + Push"); self.b_save.clicked.connect(self.save_doc)
        b_cl = QPushButton("Nowy CHANGELOG (PL+EN)"); b_cl.clicked.connect(self.gen_changelog)
        b_rm = QPushButton("Sync README & ROADMAP"); b_rm.clicked.connect(self.sync_roadmap)
        act.addWidget(self.b_save); act.addWidget(b_cl); act.addWidget(b_rm); lay.addLayout(act)
    def _switch_doc(self, mode):
        self._mode = mode; self.reload()

    def reload(self):
        pdir = self.get_pdir()
        if not pdir or not os.path.isdir(pdir): return
        br = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=pdir, capture_output=True, text=True).stdout.strip() or "brak-git"
        st = subprocess.run(["git", "status", "-s"], cwd=pdir, capture_output=True, text=True).stdout.splitlines()
        self.status_lbl.setText(f"Repo: {os.path.basename(pdir)} | Gałąź: {br} | Zmiany: {len(st)}")
        self.b_save.setEnabled(self._mode != "GIT"); self.view.setReadOnly(self._mode == "GIT")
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
