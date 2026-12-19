#!/usr/bin/env python3
import hashlib, os, re, shutil, subprocess, sys

IDE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USB_BASE = os.path.join(IDE_DIR, "thea1200_usb_base", "THEA1200")

def sha1_file(p):
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(65536), b""): h.update(c)
    return h.hexdigest()

def inspect_lha(fp):
    out = subprocess.check_output(["lha", "l", fp], text=True, errors="ignore")
    subpath, slave = "", ""
    for line in out.splitlines():
        m = re.search(r"\d+\.\d+%\s+\w+\s+\d+\s+\d+\s+(.+)$", line)
        if not m: continue
        path = m.group(1).strip()
        if path.lower().endswith(".slave") and "/" in path:
            subpath, slave = path.split("/", 1)
            break
    return subpath, slave

def build_usb(usb, lhas=None):
    dst_base = os.path.join(usb, "THEA1200")
    os.makedirs(dst_base, exist_ok=True)
    if os.path.isdir(USB_BASE):
        for r, _, fs in os.walk(USB_BASE):
            rel = os.path.relpath(r, USB_BASE)
            tr = os.path.join(dst_base, rel) if rel != "." else dst_base
            os.makedirs(tr, exist_ok=True)
            for fn in fs:
                sp, dp = os.path.join(r, fn), os.path.join(tr, fn)
                if not os.path.exists(dp):
                    shutil.copy2(sp, dp)

    demos = next((os.path.join(usb, d) for d in os.listdir(usb) if d.lower() == "demos" and os.path.isdir(os.path.join(usb, d))), os.path.join(usb, "Demos"))
    os.makedirs(demos, exist_ok=True)

    whd_xml = os.path.join(dst_base, "whdboot", "game-data", "whdload_db.xml")
    xml_txt = open(whd_xml, encoding="utf-8", errors="ignore").read()
    xml_txt = re.sub(r"\s*<!-- CUSTOM_MALEK69_START -->.*?<!-- CUSTOM_MALEK69_END -->", "", xml_txt, flags=re.S)

    for src in (lhas or []):
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(demos, os.path.basename(src)))

    entries = ["\t<!-- CUSTOM_MALEK69_START -->"]
    count = 0
    for fn in sorted(os.listdir(demos)):
        if not fn.lower().endswith(".lha"): continue
        fp = os.path.join(demos, fn)
        s1 = sha1_file(fp)
        if s1 in xml_txt: continue
        subpath, slave = inspect_lha(fp)
        if not slave: continue
        stem = os.path.splitext(fn)[0]
        entries.append(
            f'\t<game filename="{stem}" sha1="{s1}"><name>{stem}</name><subpath>{subpath}</subpath>'
            f'<slave_count>1</slave_count><slave_default>{slave}</slave_default><slave_libraries>False</slave_libraries>'
            f'<slave number="1"><filename>{slave}</filename><datapath /><custom></custom></slave>'
            f'<hardware>CHIPSET=AGA\nCPU=68040\nJIT=TRUE\nFAST_RAM=8\nPRIMARY_CONTROL=JOYSTICK\nPORT0=MOUSE\nPORT1=JOY\n'
            f'SCREEN_AUTOHEIGHT=TRUE\nSCREEN_CENTERH=SMART\nSCREEN_CENTERV=SMART</hardware></game>'
        )
        count += 1
    entries.append("\t<!-- CUSTOM_MALEK69_END -->\n</whdbooter>")
    xml_txt = xml_txt.replace("</whdbooter>", "\n".join(entries), 1)
    open(whd_xml, "w", encoding="utf-8").write(xml_txt)
    os.sync()
    return True, f"Zsynchronizowano {count} wlasnych dem w whdload_db.xml (bezstratny XML + SHA-1 OK)"

if __name__ == "__main__":
    usb = sys.argv[1] if len(sys.argv) > 1 else "/run/media/malek69/EBF6-F1CB"
    ok, msg = build_usb(usb, sys.argv[2:])
    print(msg)
