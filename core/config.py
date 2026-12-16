import os, json, glob

class StudioConfig:
    def __init__(self, base_dir=None):
        self.base_dir = base_dir or os.path.dirname(os.path.dirname(__file__))
        self.user_path = os.path.expanduser("~/.aurastudio/config.json")
        self.data = self.load()

    def load(self):
        profiles = {}
        pdir = os.path.join(self.base_dir, "profiles")
        for f in sorted(glob.glob(os.path.join(pdir, "*.json"))):
            with open(f, "r", encoding="utf-8") as fp:
                d = json.load(fp)
                profiles[d["name"]] = d
        cfg = {"fsuae_config": "", "usb_mount_base": "/run/media", "projects": profiles}
        if os.path.exists(self.user_path):
            with open(self.user_path, "r", encoding="utf-8") as fp:
                user_d = json.load(fp)
                cfg.update(user_d)
        return cfg

    def save(self):
        os.makedirs(os.path.dirname(self.user_path), exist_ok=True)
        with open(self.user_path, "w", encoding="utf-8") as fp:
            json.dump(self.data, fp, indent=2)
