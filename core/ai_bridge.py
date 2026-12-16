import os
import subprocess
from core.patcher import TimeMachinePatcher
from tools.module_guard import ModuleGuard

class AIBridge:
    def __init__(self, project_dir):
        self.project_dir = os.path.abspath(project_dir)
        self.patcher = TimeMachinePatcher(self.project_dir)
        self.guard = ModuleGuard()

    def _safe_target(self, rel):
        target = os.path.abspath(os.path.join(self.project_dir, rel.lstrip("/\\")))
        return target if os.path.commonpath([self.project_dir, target]) == self.project_dir else None

    def write_clean_file(self, rel, code, label="AI Update", auto_push=True):
        target = self._safe_target(rel)
        if not target:
            return False, f"Odrzucono niebezpieczną ścieżkę poza projektem: {rel}"
        if rel.endswith(".py"):
            ok, msg = self.guard.validate_python_code(code, rel)
            if not ok:
                return False, msg
        self.patcher.create_savepoint(f"Before {label}: {rel}")
        ok, msg = self.guard.safe_write_module(target, code)
        if not ok:
            return False, msg
        if os.path.isdir(os.path.join(self.project_dir, ".git")):
            subprocess.run(["git", "add", "--", rel], cwd=self.project_dir, check=False)
            subprocess.run(["git", "commit", "-q", "-m", f"{label}: {rel}"], cwd=self.project_dir, check=False)
            if auto_push:
                subprocess.Popen(["git", "push", "-q"], cwd=self.project_dir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True, f"Zapisano czysto: {rel}"
