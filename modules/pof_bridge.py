import os, sys, importlib.util

class PofBridge:
    def _load_extractor(self, project_dir):
        if not project_dir:
            return None
        script = os.path.join(project_dir, "tools", "fs2_pof_extract.py")
        if not os.path.exists(script):
            return None
        spec = importlib.util.spec_from_file_location("fs2_pof_extract", script)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def list_vp_models(self, project_dir, vp_path):
        mod = self._load_extractor(project_dir)
        if not mod or not os.path.exists(vp_path):
            return []
        return sorted(mod.list_vp_pofs(vp_path))

    def extract_for_viewer(self, project_dir, vp_path, pof_name, max_tris=420):
        mod = self._load_extractor(project_dir)
        if not mod:
            return None, None
        data = mod.read_vp_file(vp_path, pof_name) if vp_path else open(pof_name, "rb").read()
        res = mod.parse_pof_full(data, max_tris=max_tris)
        return res.get("verts", []), res.get("tris", [])
