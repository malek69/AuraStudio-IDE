import os

class ModImporter:
    def find_existing_tools(self, project_dir):
        if not project_dir:
            return []
        tdir = os.path.join(project_dir, "tools")
        if not os.path.isdir(tdir):
            return []
        return sorted([os.path.join(tdir, f) for f in os.listdir(tdir) if f.endswith((".py", ".sh"))])
