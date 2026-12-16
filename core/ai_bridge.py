import os, subprocess
from core.patcher import TimeMachinePatcher
from tools.module_guard import ModuleGuard

class AIBridge:
    def __init__(self, project_dir):
        self.project_dir = project_dir
        self.patcher = TimeMachinePatcher(project_dir)
        self.guard = ModuleGuard()

    def write_clean_file(self, rel, code, label="AI Update"):
        if rel.endswith(".py"):
            ok, msg = self.guard.validate_python_code(code, rel)
            if not ok: return False, msg
        self.patcher.create_savepoint(label)
        target = os.path.join(self.project_dir, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        open(target, "w", encoding="utf-8").write(code)
        subprocess.run(["git", "add", "."], cwd=self.project_dir, check=False)
        subprocess.run(["git", "commit", "-q", "-m", label], cwd=self.project_dir, check=False)
        subprocess.run(["git", "push", "-q"], cwd=self.project_dir, check=False)
        return True, f"Zapisano czysto (100% wciec): {rel}"
