import os, shutil

class DesktopScriptImporter:
    def scan_scripts(self):
        folders = [os.path.expanduser("~/Desktop"), os.path.expanduser("~/Pulpit")]
        found = []
        for folder in folders:
            if os.path.exists(folder):
                for f in os.listdir(folder):
                    if f.endswith(".sh"):
                        found.append({"name": f, "path": os.path.join(folder, f)})
        return found

    def archive_desktop_scripts(self):
        backup = os.path.expanduser("~/.aurastudio/imported_scripts")
        os.makedirs(backup, exist_ok=True)
        imported = []
        for item in self.scan_scripts():
            dst = os.path.join(backup, item["name"])
            shutil.copy2(item["path"], dst)
            imported.append({"name": item["name"], "path": dst})
        return imported
