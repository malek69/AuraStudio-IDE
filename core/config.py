import os, json

DEFAULT_CONFIG = {
    "fsuae_config": "~/Documents/FS-UAE/Configurations/Default.fs-uae",
    "usb_mount_base": "/run/media",
    "projects": {
        "Astral Frontier: Solaris": {
            "path": "~/freespace2-thea1200",
            "fallback_path": "~/astral-frontier-aga",
            "theme": "#0b132b;#3b82f6",
            "build_cmd": "python3 tools/build_fs2.py",
            "mod_pack": "packs/slrs-assets"
        },
        "Aura3D Engine": {
            "path": "~/Aura3D",
            "theme": "#0f172a;#10b981",
            "build_cmd": "./build.sh"
        },
        "Vector Engine": {
            "path": "~/Vector-Engine",
            "theme": "#111827;#f59e0b",
            "build_cmd": "./build_all.sh"
        }
    }
}

class StudioConfig:
    def __init__(self):
        self.path = os.path.expanduser("~/.aurastudio/config.json")
        self.data = self.load()

    def load(self):
        if os.path.exists(self.path):
            with open(self.path, "r", encoding="utf-8") as f:
                return json.load(f)
        self.save(DEFAULT_CONFIG)
        return DEFAULT_CONFIG

    def save(self, data=None):
        if data is not None:
            self.data = data
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)
