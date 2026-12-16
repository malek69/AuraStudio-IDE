import os, json, subprocess, hashlib
from datetime import datetime

class TimeMachinePatcher:
    def __init__(self, project_dir):
        self.project_dir = project_dir
        self.history_file = os.path.join(project_dir, ".aura_history.json")

    def create_savepoint(self, label):
        subprocess.run(["git", "add", "."], cwd=self.project_dir, check=False)
        ts = datetime.now().strftime("%H:%M:%S")
        msg = f"[TimeMachine {ts}] {label}"
        subprocess.run(["git", "commit", "-m", msg], cwd=self.project_dir, check=False)
        return msg

    def apply_micromodule(self, rel_path, search_block, replace_block, label="Auto-poprawka"):
        target = os.path.join(self.project_dir, rel_path)
        if not os.path.exists(target):
            return False, f"Brak pliku: {rel_path}"
        with open(target, "r", encoding="utf-8") as f:
            content = f.read()
        if replace_block in content and replace_block != search_block:
            return True, "Zmiana juz istnieje (pominieto duplikat)"
        if search_block not in content:
            return False, "Nie znaleziono fragmentu do podmiany"
        self.create_savepoint(label)
        new_content = content.replace(search_block, replace_block, 1)
        with open(target, "w", encoding="utf-8") as f:
            f.write(new_content)
        return True, f"Zapisano: {rel_path} (utworzono punkt przywracania)"

    def undo_last(self):
        res = subprocess.run(["git", "reset", "--hard", "HEAD~1"], cwd=self.project_dir, capture_output=True, text=True)
        return res.returncode == 0, "Cofnieto ostatnia zmiana" if res.returncode == 0 else "Brak zmian do cofniecia"
