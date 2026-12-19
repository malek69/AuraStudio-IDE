import json, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from build_thea1200_usb import build_usb

class Thea1200Deployer:
    def find_usb_sticks(self):
        sticks = []
        try:
            out = subprocess.check_output(["lsblk", "-J", "-o", "NAME,TRAN,LABEL,MOUNTPOINT"], text=True)
            data = json.loads(out)
            def walk(devs, is_usb=False):
                for d in devs:
                    u = is_usb or (d.get("tran") == "usb")
                    mp = d.get("mountpoint")
                    lbl = (d.get("label") or "").lower()
                    if u and mp and os.path.isdir(mp) and lbl != "gry":
                        sticks.append(mp)
                    walk(d.get("children") or [], u)
            walk(data.get("blockdevices") or [])
        except Exception:
            pass
        return sticks

    def _validate_lha(self, fp):
        try:
            out = subprocess.check_output(["lha", "l", fp], text=True, errors="ignore")
            if "s/startup-sequence" in out.lower():
                return False, f"Pominieto {os.path.basename(fp)}: zawiera S/startup-sequence"
            raw = sum(int(m.group(1)) for l in out.splitlines() if (m := re.search(r"\]\s+(\d+)\s+\d+\.\d+%", l)))
            if raw > 16.0 * 1024 * 1024:
                return False, f"Zablokowano {os.path.basename(fp)}: {raw/(1024*1024):.2f} MB > 16 MB ExpMem"
        except Exception:
            pass
        return True, "OK"

    def prepare_usb_stick(self, usb_path=None):
        sticks = [usb_path] if usb_path else self.find_usb_sticks()
        if not sticks: return False, "Nie wykryto pendrive USB (wloz pendrive FAT32/exFAT i zamontuj go)"
        return build_usb(sticks[0])

    def deploy_project(self, source_dir, project_name):
        sticks = self.find_usb_sticks()
        if not sticks: return False, "Nie wykryto pendrive USB (wloz pendrive FAT32/exFAT i zamontuj go)"
        scan_dirs = [d for d in (source_dir, os.path.join(source_dir, "releases")) if os.path.isdir(d)]
        lhas = []
        for sdir in scan_dirs:
            for f in sorted(os.listdir(sdir)):
                fp = os.path.join(sdir, f)
                if not os.path.isfile(fp): continue
                if f.lower().endswith('.lha'):
                    ok, _ = self._validate_lha(fp)
                    if ok: lhas.append(fp)
                elif f.lower().endswith(('.zip', '.adf')) and sdir == source_dir:
                    target = os.path.join(sticks[0], "THEA1200", project_name)
                    os.makedirs(target, exist_ok=True)
                    shutil.copy2(fp, os.path.join(target, f))
        ok, msg = build_usb(sticks[0], lhas)
        return ok, f"[{sticks[0]}]\n{msg}"
