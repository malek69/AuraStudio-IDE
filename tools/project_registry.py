import os, json

DEFAULT_PROJECTS = {
    "Astral Frontier: Solaris": {
        "repo": "astral-frontier-aga",
        "theme": "#0b132b;#3b82f6",
        "engine": "Aura3D",
        "build_cmd": "./run_fs2.sh"
    },
    "Aether Falcon: Vanguard": {
        "repo": "aether-falcon-vanguard",
        "theme": "#091721;#06b6d4",
        "engine": "Aura3D + Vector",
        "build_cmd": "python3 tools/build_release.py --profile thea1200_pl"
    },
    "Aura3D Engine": {
        "repo": "Aura3D",
        "theme": "#0f172a;#10b981",
        "engine": "Aura3D",
        "build_cmd": "./build.sh"
    },
    "Vector Engine": {
        "repo": "Vector-Engine",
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
        repo = self.projects[project_key]["repo"]
        for base in [os.path.expanduser("~"), os.path.expanduser("~/GitHub"), os.path.expanduser("~/projects")]:
            p = os.path.join(base, repo)
            if os.path.isdir(p):
                return p
        return None
