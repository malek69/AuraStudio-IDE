import os, hashlib, shutil, subprocess

class EngineSync:
    SHARED_FILES = [
        "engine/aura3d_v2.i",
        "engine/c2p_chunky.i",
        "engine/gfx_engine.i"
    ]

    def _file_hash(self, path):
        if not os.path.exists(path):
            return None
        with open(path, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()[:8]

    def check_status(self, project_paths):
        report = {}
        for rel in self.SHARED_FILES:
            report[rel] = {}
            for name, p in project_paths.items():
                if p:
                    report[rel][name] = self._file_hash(os.path.join(p, rel))
        return report

    def sync_file(self, src_project_dir, dst_project_dir, rel_path):
        src = os.path.join(src_project_dir, rel_path)
        dst = os.path.join(dst_project_dir, rel_path)
        if not os.path.exists(src):
            return False, f"Brak pliku zrodlowego: {rel_path}"
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        return True, f"Zsynchronizowano: {rel_path}"
