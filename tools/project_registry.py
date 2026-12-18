import os
import json
from core.config import StudioConfig

class ProjectRegistry:
    def __init__(self):
        self.cfg = StudioConfig()
        self.projects = self.cfg.data["projects"]

    def reload(self): self.cfg.data = self.cfg.load(); self.projects = self.cfg.data.get("projects", {})
    def get_active_projects(self):
        self.reload()
        active = set()
        for k, v in self.projects.items():
            if v.get("enabled", True):
                active.add(k)
                for eng in v.get("linked_engines", []):
                    if eng in self.projects:
                        active.add(eng)
        return [k for k in self.projects.keys() if k in active]

    def set_project_enabled(self, name, enabled):
        if name in self.projects:
            self.projects[name]["enabled"] = bool(enabled)
            self.cfg.save()

    def find_local_path(self, project_key):
        if project_key not in self.projects:
            return None
        p = self.projects[project_key].get("_path", self.projects[project_key].get("path", ""))
        fb = self.projects[project_key].get("fallback_path", "")
        for cand in [p, fb]:
            exp = os.path.expanduser(cand) if cand else None
            if exp and os.path.isdir(exp):
                return exp
        return None

    def add_project_profile(self, name, folder_path, theme="#0f172a;#10b981", build_cmd="./build.sh"):
        safe_name = "".join([c for c in name.lower() if c.isalnum()]) or "project"
        prof_path = os.path.join(self.cfg.base_dir, "profiles", f"{safe_name}.json")
        os.makedirs(os.path.dirname(prof_path), exist_ok=True)
        data = {
            "name": name,
            "path": folder_path,
            "theme": theme,
            "build_cmd": build_cmd,
            "enabled": True,
        }
        tmp_path = f"{prof_path}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, prof_path)
        self.projects[name] = data
        self.cfg.save()
        return prof_path
