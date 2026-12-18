import os
import subprocess
from core.patcher import TimeMachinePatcher
from tools.module_guard import ModuleGuard

class AIBridge:
    BLOCKED_PREFIXES = (".git", ".aurastudio", "agent.sh")
    SENSITIVE_EXTS = (".env", ".pem", ".key", ".p12")
    SENSITIVE_NAMES = ("id_rsa", "id_ed25519", "secrets.json", "secrets.yml")

    def __init__(self, project_dir):
        self.project_dir = os.path.abspath(project_dir)
        self.patcher = TimeMachinePatcher(self.project_dir)
        self.guard = ModuleGuard()

    def _safe_target(self, rel):
        clean_rel = rel.lstrip("/\\")
        parts = os.path.normpath(clean_rel).split(os.sep)
        if not parts or parts[0] in self.BLOCKED_PREFIXES or ".." in parts:
            return None
        target = os.path.abspath(os.path.join(self.project_dir, clean_rel))
        return target if os.path.commonpath([self.project_dir, target]) == self.project_dir else None

    def _is_sensitive(self, rel):
        name = os.path.basename(rel).lower()
        return name in self.SENSITIVE_NAMES or name.startswith(".env") or name.endswith(self.SENSITIVE_EXTS)

    def sync_remote(self):
        if os.path.isdir(os.path.join(self.project_dir, ".git")):
            subprocess.Popen(["git", "push", "-q"], cwd=self.project_dir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def write_clean_file(self, rel, code, label="AI Update", auto_push=True):
        target = self._safe_target(rel)
        if not target:
            return False, f"Odrzucono chroniona lub niebezpieczna sciezke: {rel}"
        if rel.endswith(".py"):
            ok, msg = self.guard.validate_python_code(code, rel)
            if not ok:
                return False, msg
        self.patcher.create_savepoint(f"Before {label}: {rel}")
        ok, msg = self.guard.safe_write_module(target, code)
        if not ok:
            return False, msg
        if self._is_sensitive(rel):
            return True, f"Zapisano lokalnie (pominieto git dla bezpieczenstwa): {rel}"
        if os.path.isdir(os.path.join(self.project_dir, ".git")):
            subprocess.run(["git", "add", "--", rel], cwd=self.project_dir, check=False)
            subprocess.run(["git", "commit", "-q", "-m", f"{label}: {rel}"], cwd=self.project_dir, check=False)
            if auto_push:
                self.sync_remote()
        return True, f"Zapisano czysto: {rel}"
