import os, re, subprocess
from core.patcher import TimeMachinePatcher
from tools.module_guard import ModuleGuard

class AIBridge:
    def __init__(self, project_dir):
        self.project_dir = project_dir
        self.patcher = TimeMachinePatcher(project_dir)
        self.guard = ModuleGuard()

    def process_packet(self, raw_text):
        m = re.search(r"path=\"([^\"]+)\"[^>]*>>>\s*\n?(.*)", raw_text, re.S)
        if not m: return False, "Zly naglowek pakietu"
        rel, code = m.group(1), m.group(2)
        if rel.endswith(".py"):
            ok, msg = self.guard.validate_python_code(code, rel)
            if not ok: return False, msg
        self.patcher.create_savepoint(f"Update {rel}")
        target = os.path.join(self.project_dir, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        open(target, "w", encoding="utf-8").write(code)
        subprocess.run(["git", "add", "."], cwd=self.project_dir, check=False)
        subprocess.run(["git", "commit", "-q", "-m", f"Update {rel}"], cwd=self.project_dir, check=False)
        subprocess.run(["git", "push", "-q"], cwd=self.project_dir, check=False)
        return True, f"Zapisano i wypchnieto: {rel}"
