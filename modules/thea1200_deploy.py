import os, shutil

class Thea1200Deployer:
    def find_usb_sticks(self):
        user = os.environ.get("USER", "malek")
        base = f"/run/media/{user}"
        if not os.path.exists(base):
            return []
        return [os.path.join(base, d) for d in os.listdir(base) if os.path.isdir(os.path.join(base, d))]

    def deploy_project(self, source_dir, project_name):
        sticks = self.find_usb_sticks()
        if not sticks:
            return False, "Nie wykryto pendrive USB pod THEA1200"
        target = os.path.join(sticks[0], "THEA1200", project_name)
        os.makedirs(target, exist_ok=True)
        count = 0
        for f in os.listdir(source_dir):
            if f.endswith(('.zip', '.lha', '.adf')):
                shutil.copy2(os.path.join(source_dir, f), os.path.join(target, f))
                count += 1
        return True, f"Wgrano {count} paczek na pendrive {sticks[0]}"
