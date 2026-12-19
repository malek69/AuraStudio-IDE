import os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from build_thea1200_usb import build_usb

class Thea1200Deployer:
    def find_usb_sticks(self):
        user = os.environ.get("USER", "user")
        base = f"/run/media/{user}"
        if not os.path.exists(base): return []
        return [os.path.join(base, d) for d in os.listdir(base) if os.path.isdir(os.path.join(base, d))]

    def _validate_lha(self, fp):
        try:
            out = subprocess.check_output(["lha", "l", fp], text=True, errors="ignore")
            if "s/startup-sequence" in out.lower():
                return False, f"Zablokowano {os.path.basename(fp)}: zawiera S/startup-sequence!"
            raw = sum(int(m.group(1)) for l in out.splitlines() if (m := re.search(r"\]\s+(\d+)\s+\d+\.\d+%", l)))
            if raw > 16.0 * 1024 * 1024:
                return False, f"Zablokowano {os.path.basename(fp)}: {raw/(1024*1024):.2f} MB > 16 MB ExpMem!"
        except Exception:
            pass
        return True, "OK"

    def prepare_usb_stick(self, usb_path=None):
        sticks = [usb_path] if usb_path else self.find_usb_sticks()
        if not sticks: return False, "Nie wykryto pendrive USB pod THEA1200"
        return build_usb(sticks[0])

    def deploy_project(self, source_dir, project_name):
        sticks = self.find_usb_sticks()
        if not sticks: return False, "Nie wykryto pendrive USB pod THEA1200"
        lhas = []
        for f in os.listdir(source_dir):
            fp = os.path.join(source_dir, f)
            if f.lower().endswith('.lha'):
                ok, msg = self._validate_lha(fp)
                if not ok: return False, msg
                lhas.append(fp)
            elif f.lower().endswith(('.zip', '.adf')):
                target = os.path.join(sticks[0], "THEA1200", project_name)
                os.makedirs(target, exist_ok=True)
                shutil.copy2(fp, os.path.join(target, f))
        return build_usb(sticks[0], lhas)
