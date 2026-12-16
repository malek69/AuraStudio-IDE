import json, os
from core.patcher import TimeMachinePatcher
from tools.module_guard import ModuleGuard

class AIBridge:
    def __init__(self, project_dir):
        self.project_dir = project_dir
        self.patcher = TimeMachinePatcher(project_dir)
        self.guard = ModuleGuard()

    def process_packet(self, raw_text):
        try:
            data = json.loads(raw_text)
            action = data.get("action")
            rel_path = data.get("file")
            label = data.get("label", "AI Micro-Update")
            if action == "write_file":
                code = data.get("code", "")
                if rel_path.endswith(".py"):
                    ok, msg = self.guard.validate_python_code(code, rel_path)
                    if not ok:
                        return False, msg
                self.patcher.create_savepoint(label)
                target = os.path.join(self.project_dir, rel_path)
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with open(target, "w", encoding="utf-8") as f:
                    f.write(code)
                return True, f"Zapisano modul: {rel_path}"
            elif action == "patch":
                return self.patcher.apply_micromodule(rel_path, data["search"], data["replace"], label)
            return False, "Nieznana akcja pakietu"
        except Exception as e:
            return False, f"Blad pakietu: {e}"
