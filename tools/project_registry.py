import os
from core.config import StudioConfig

class ProjectRegistry:
    def __init__(self):
        self.cfg = StudioConfig()
        self.projects = self.cfg.data["projects"]

    def find_local_path(self, project_key):
        p = self.projects[project_key].get("path", "")
        fb = self.projects[project_key].get("fallback_path", "")
        for cand in [p, fb]:
            exp = os.path.expanduser(cand) if cand else None
            if exp and os.path.isdir(exp):
                return exp
        return None

    def set_project_path(self, project_key, new_path):
        self.projects[project_key]["path"] = new_path
        self.cfg.save()
