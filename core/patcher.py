import os, subprocess
from datetime import datetime

class TimeMachinePatcher:
    def __init__(self, project_dir):
        self.project_dir = os.path.abspath(project_dir)

    def _safe_target(self, rel_path):
        target = os.path.abspath(os.path.join(self.project_dir, rel_path.lstrip("/\\")))
        return target if os.path.commonpath([self.project_dir, target]) == self.project_dir else None

    def _is_git_repo(self):
        return os.path.isdir(os.path.join(self.project_dir, ".git"))

    def create_savepoint(self, label, paths=None):
        if not self._is_git_repo():
            return "Pominięto punkt przywracania (brak repozytorium Git)"
        add_cmd = ["git", "add", "--"] + paths if paths else ["git", "add", "-u"]
        subprocess.run(add_cmd, cwd=self.project_dir, check=False)
        msg = f"[TimeMachine {datetime.now().strftime('%H:%M:%S')}] {label}"
        subprocess.run(["git", "commit", "-q", "-m", msg], cwd=self.project_dir, check=False)
        return msg

    def undo_last(self):
        if not self._is_git_repo():
            return False, "Brak repozytorium Git"
        log = subprocess.run(["git", "log", "-1", "--pretty=%s"], cwd=self.project_dir, capture_output=True, text=True)
        if "[TimeMachine" not in (log.stdout or ""):
            return False, "Ostatni commit nie pochodzi z TimeMachine (przerwano dla bezpieczeństwa)"
        res = subprocess.run(["git", "revert", "--no-edit", "HEAD"], cwd=self.project_dir, capture_output=True, text=True)
        return res.returncode == 0, "Cofnięto ostatnią zmianę TimeMachine" if res.returncode == 0 else "Nie udało się cofnąć zmiany"
