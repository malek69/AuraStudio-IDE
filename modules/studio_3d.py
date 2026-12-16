import os

class Studio3DManager:
    DEFAULT_EXTS = (".msh", ".pof", ".obj", ".vec", ".bin")
    IGNORE_DIRS = {".git", "archive_proto", "__pycache__"}

    def scan_models(self, project_dir):
        if not project_dir or not os.path.isdir(project_dir):
            return []
        models = []
        for root, dirs, files in os.walk(project_dir):
            dirs[:] = [d for d in dirs if d not in self.IGNORE_DIRS]
            for f in files:
                if f.lower().endswith(self.DEFAULT_EXTS):
                    full = os.path.join(root, f)
                    size_kb = round(os.path.getsize(full) / 1024.0, 1)
                    rel = os.path.relpath(full, project_dir)
                    models.append({"name": f, "path": rel, "size_kb": size_kb})
        return sorted(models, key=lambda x: x["name"])
