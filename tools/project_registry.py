import os, json

DEFAULT_PROJECTS = {
    "Astral Frontier: Solaris": {
        "repos": ["freespace2-thea1200", "astral-frontier-aga"],
        "theme": "#0b132b;#3b82f6",
        "engine": "Aura3D",
        "build_cmd": "python3 tools/build_fs2.py",
        "mod_pack": "packs/slrs-assets"
    },
    "Aura3D Engine": {
        "repos": ["Aura3D", "Aura3D-Engine"],
        "theme": "#0f172a;#10b981",
        "engine": "Aura3D",
        "build_cmd": "./build.sh"
    },
    "Vector Engine": {
        "repos": ["Vector-Engine"],
        "theme": "#111827;#f59e0b",
        "engine": "Vector",
        "build_cmd": "./build_all.sh"
    }
}

class ProjectRegistry:
    def __init__(self):
        self.config_path = os.path.expanduser("~/.aurastudio/projects.json")
        self.projects = self._load()

    def _load(self):
        if os.path.exists(self.config_path):
            with open(self.config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return DEFAULT_PROJECTS

    def find_local_path(self, project_key):
        repos = self.projects[project_key].get("Repos", self.projects[project_key].get("repos", []))
        for repo in repos:
            for base in [os.path.expanduser("~"), os.path.expanduser("~/GitHub"), os.path.expanduser("~/projects")]:
                p = os.path.join(base, repo)
                if os.path.isdir(p):
                    return p
        return None
