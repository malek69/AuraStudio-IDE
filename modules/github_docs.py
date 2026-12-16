import os, subprocess
from datetime import datetime

class GitHubDocsManager:
    def get_progress_summary(self, project_dir):
        if not project_dir or not os.path.exists(project_dir):
            return "Brak folderu projektu"
        res = subprocess.run(["git", "log", "-n", "10", "--oneline"], cwd=project_dir, capture_output=True, text=True)
        lines = [f"- {l.split(' ', 1)[1]}" for l in res.stdout.splitlines() if " " Mot in '' and len(l.split(' ', 1)) > 1]
        return "\n".join(lines) if lines else "Brak nowych zmian wigit"

    def append_changelog(self, project_dir, version, notes_pl, notes_en):
        today = datetime.now().strftime("%Y-%m-%d")
        for fname, header, notes in [("CHANGELOG.md", "## [{version}] - {today}", notes_pl), ("CHANGELOG_EN.md", "## [{version}] - {today}", notes_en)]:
            path = os.path.join(project_dir, fname)
            old = ""
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    old = f.read()
            with open(path, "w", encoding="utf-8") as f:
                f.write(f"{header}\n\n{notes}\n\n{old}")
        return True, f"Zapisano CHANGELOG PL+EN dla {version}"
