import os, subprocess
from datetime import datetime
from core.milestones import load_ms

class GitHubDocsManager:
    def suggest_next_version(self, project_dir):
        import re
        cl = os.path.join(project_dir, "CHANGELOG.md")
        if os.path.exists(cl):
            m = re.search(r"##\s*\[v?(\d+)\.(\d+)\.(\d+)\]", open(cl, encoding="utf-8").read())
            if m:
                return f"v{m.group(1)}.{m.group(2)}.{int(m.group(3)) + 1}"
        res = subprocess.run(["git", "tag", "--sort=-v:refname"], cwd=project_dir, capture_output=True, text=True)
        for ln in res.stdout.splitlines():
            m = re.match(r"^v?(\d+)\.(\d+)\.(\d+)$", ln.strip())
            if m:
                return f"v{m.group(1)}.{m.group(2)}.{int(m.group(3)) + 1}"
        return "v1.0.0"

    def get_progress_summary(self, project_dir):
        return self.summarize_recent_commits(project_dir)

    def summarize_recent_commits(self, project_dir, count=10):
        res = subprocess.run(["git", "log", "-n", str(count), "--oneline"], cwd=project_dir, capture_output=True, text=True)
        lines = [f"- {l.split(' ', 1)[1]}" for l in res.stdout.splitlines() if " " in l]
        return "\n".join(lines) if lines else "- Brak nowych zmian w repozytorium"

    def append_changelog(self, project_dir, version, notes_pl, notes_en, push=True):
        today = datetime.now().strftime("%Y-%m-%d")
        commits = self.summarize_recent_commits(project_dir)
        for fname, title, notes in [
            ("CHANGELOG.md", "# Changelog", notes_pl or commits),
            ("CHANGELOG_EN.md", "# Changelog (EN)", notes_en or commits),
        ]:
            path = os.path.join(project_dir, fname)
            old = open(path, "r", encoding="utf-8").read() if os.path.exists(path) else ""
            body = old[len(title):].lstrip("\r\n") if old.startswith(title) else old.lstrip("\r\n")
            entry = f"{title}\n\n## [{version}] - {today}\n\n{notes.strip()}\n\n{body}".rstrip() + "\n"
            with open(path, "w", encoding="utf-8") as f:
                f.write(entry)
        self._git_sync_docs(project_dir, ["CHANGELOG.md", "CHANGELOG_EN.md"], f"Docs: CHANGELOG {version}", push)
        return True, f"Zapisano i zsynchronizowano CHANGELOG PL+EN dla {version}"

    def sync_readme_roadmap(self, project_dir, project_name, push=True):
        fp, items = load_ms(project_dir)
        done = sum(1 for x in items if x["done"])
        total = len(items)
        pct = int((done / total) * 100) if total else 0
        lines = [f"- [{'x' if x['done'] else ' '}] {x['text']}" for x in items] or ["- [ ] Brak zdefiniowanych kamieni milowych"]
        block = f"<!-- AURA_STATUS_START -->\n## Status Projektu ({pct}% — {done}/{total})\n\n" + "\n".join(lines) + "\n<!-- AURA_STATUS_END -->"
        readme = os.path.join(project_dir, "README.md")
        cur = open(readme, "r", encoding="utf-8").read() if os.path.exists(readme) else f"# {project_name}\n\n"
        if "<!-- AURA_STATUS_START -->" in cur and "<!-- AURA_STATUS_END -->" in cur:
            pre = cur.split("<!-- AURA_STATUS_START -->")[0]
            post = cur.split("<!-- AURA_STATUS_END -->")[1]
            new_txt = pre + block + post
        else:
            new_txt = cur.rstrip() + "\n\n" + block + "\n"
        with open(readme, "w", encoding="utf-8") as f:
            f.write(new_txt)
        files = ["README.md"] + ([os.path.basename(fp)] if fp and os.path.basename(fp) != "README.md" else [])
        self._git_sync_docs(project_dir, files, f"Docs: Update README & Roadmap ({pct}%)", push)
        return True, f"Zaktualizowano README.md ({pct}% kamieni milowych) i wypchnięto na GitHub!"

    def _git_sync_docs(self, pdir, files, msg, push):
        if not os.path.isdir(os.path.join(pdir, ".git")): return
        subprocess.run(["git", "add", "--"] + files, cwd=pdir, check=False)
        subprocess.run(["git", "commit", "-q", "-m", msg], cwd=pdir, check=False)
        if push:
            subprocess.Popen(["git", "push", "-q"], cwd=pdir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
