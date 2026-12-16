import os, glob

class Studio3DManager:
    DEFAULT_EXTS = (".msh", ".pof", ".obj", ".vec", ".bin")

    def scan_models(self, project_dir):
        if not project_dir or not os.path.exists(project_dir):
            return []
        models = []
        for root, dirs, files in os.walk(project_dir):
            if ".git" in root or "archive_proto" in root:
                continue
            for f in files:
                if f.lower().endswith(self.DEFAULT_EXTS):
                    full = os.path.join(root, f)
                    size_kb = round(os.path.getsize(full) / 1024.0, 1)
                    rel = os.path.relpath(full, project_dir)
                    models.append({"name": f, "path": rel, "size_kb": size_kb})
        return sorted(models, key=lambda x: x["name"])
