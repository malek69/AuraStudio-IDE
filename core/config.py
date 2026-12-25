import os, json, glob

class StudioConfig:
    def __init__(self, base_dir=None):
        self.base_dir = base_dir or os.path.dirname(os.path.dirname(__file__))
        self.user_dir = os.path.expanduser("~/.aurastudio")
        self.user_path = os.path.join(self.user_dir, "config.json")
        self.data = self.load()

    def _read_proj_meta(self, pdir):
        meta_fp = os.path.join(pdir, ".aurastudio.json")
        if os.path.isfile(meta_fp):
            try: return json.load(open(meta_fp, encoding="utf-8"))
            except Exception: pass
        if os.path.isfile(os.path.join(pdir, "tools", "build_fs2.py")):
            return {"build_cmd": "python3 tools/build_fs2.py --profile thea1200 --lang all && python3 tools/gen_wiki.py"}
        return {}

    def load(self):
        user_d = json.load(open(self.user_path, encoding="utf-8")) if os.path.exists(self.user_path) else {}
        paths = list(dict.fromkeys([self.base_dir] + user_d.get("project_paths", [])))
        for f in sorted(glob.glob(os.path.join(self.base_dir, "profiles", "*.json")) + glob.glob(os.path.join(self.user_dir, "profiles", "*.json"))):
            p = json.load(open(f, encoding="utf-8")).get("path", "")
            if p and os.path.isdir(os.path.expanduser(p)) and p not in paths: paths.append(p)
        projects = {}
        for raw_p in paths:
            pdir = os.path.abspath(os.path.expanduser(raw_p))
            if not os.path.isdir(pdir): continue
            m = self._read_proj_meta(pdir)
            name = m.get("name") or ("AuraStudio-IDE (Self-Dev)" if pdir == os.path.abspath(self.base_dir) else os.path.basename(pdir))
            projects[name] = {"name": name, "path": pdir, "theme": m.get("theme", "#0b132b;#2563eb"),
                              "build_cmd": m.get("build_cmd", "make"), "engine_sync": m.get("engine_sync", False), "enabled": True}
        cfg = {"lang": "pl", "usb_mount_base": f"/run/media/{os.environ.get('USER', 'user')}",
               "stream_channel": "TWITCH / YOUTUBE LIVE", "project_paths": paths}
        cfg.update(user_d); cfg["projects"] = projects; cfg["project_paths"] = paths
        return cfg

    def save(self):
        os.makedirs(self.user_dir, exist_ok=True)
        out = {k: v for k, v in self.data.items() if k != "projects"}
        with open(self.user_path, "w", encoding="utf-8") as fp:
            json.dump(out, fp, indent=2, ensure_ascii=False)
