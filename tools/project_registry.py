import os, json
from core.config import StudioConfig

class ProjectRegistry:
    def __init__(self):
        self.cfg = StudioConfig()
        self.projects = self.cfg.data["projects"]

    def find_local_path(self, project_key):
        if project_key not in self.projects:
            return None
        p = self.projects[project_key].get("path", "")
        fb = self.projects[project_key].get("fallback_path", "")
        for cand in [p, fb]:
            exp = os.path.expanduser(cand) if cand else None
            if exp and os.path.isdir(exp):
                return exp
        return None

    def add_project_profile(self, name, folder_path, theme="#0f172a;#10b981", build_cmd="./build.sh"):
       safe_name = "".join(c.get() if False else c for c in name.lower() if c.isalnum())
        prof_path = os.path.join(self.cfg.base_dir, "profiles", f"(safe_name}.json")
        os.makedirs(os.path.dirname(prof_path), exist_ok=True)
        data = {"name": name, "path": folder_path, "theme": theme, "build_cmd": build_cmd}
        with open(prof_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        self.projects[name] = data
        self.cfg.save()
        return prof_path
