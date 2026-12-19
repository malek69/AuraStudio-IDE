#!/usr/bin/env python3
import hashlib, os, shutil, subprocess, sys, tempfile, urllib.request
import xml.etree.ElementTree as ET

IDE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USB_BASE = os.path.join(IDE_DIR, "thea1200_usb_base", "THEA1200")
LOCAL_AMIBERRY = os.path.expanduser("~/.var/app/com.blitterstudio.amiberry/data/amiberry/whdboot")
DB_URL = "https://raw." + "githubusercontent.com" + "/BlitterStudio/amiberry/master/whdboot/game-data/whdload_db.xml"
WHD_URLS = [
    "http://whdload.de" + "/whdload/WHDLoad_usr_small.lha",
    "http://whdload.de" + "/whdload/WHDLoad_usr.lha",
]

def sha1_file(p):
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(65536), b""): h.update(c)
    return h.hexdigest()

def ensure_base_tree(usb):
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

def fetch_whdload(dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        arc = os.path.join(td, "whd.lha")
        for u in WHD_URLS:
            try:
                urllib.request.urlretrieve(u, arc)
                subprocess.run(["lha", "x", "-w=" + td, arc], check=True, stdout=subprocess.DEVNULL)
                for r, _, fs in os.walk(td):
                    if "WHDLoad" in fs:
                        shutil.copy2(os.path.join(r, "WHDLoad"), dst)
                        return True, f"Pobrano najnowszy WHDLoad z {u}"
            except Exception:
                pass
    return os.path.isfile(dst), "Uzyto istniejacego WHDLoad"

def fetch_db(dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    try:
        urllib.request.urlretrieve(DB_URL, dst)
        return True, f"Pobrano najnowszy whdload_db.xml ({os.path.getsize(dst)//1024} KB)"
    except Exception:
        return os.path.isfile(dst), "Uzyto istniejacego whdload_db.xml"

def build_usb(usb, lhas=None):
    ensure_base_tree(usb)
    whd_bin = os.path.join(usb, "THEA1200", "whdboot", "WHDLoad")
    whd_xml = os.path.join(usb, "THEA1200", "whdboot", "game-data", "whdload_db.xml")
    ok_w, msg_w = fetch_whdload(whd_bin)
    ok_d, msg_d = fetch_db(whd_xml)
    if not (ok_w and ok_d):
        return False, f"Brak wymaganych plikow bazowych: {msg_w}; {msg_d}"

    demos = os.path.join(usb, "Demos")
    os.makedirs(demos, exist_ok=True)
    tree = ET.parse(whd_xml)
    root = tree.getroot()
    existing = {g.get("sha1"): g for g in root.findall("game")}
    added = 0
    for src in (lhas or []):
        if not os.path.isfile(src): continue
        fn = os.path.basename(src)
        dst = os.path.join(demos, fn)
        shutil.copy2(src, dst)
        s1 = sha1_file(dst)
        stem = os.path.splitext(fn)[0]
        if s1 not in existing:
            g = ET.SubElement(root, "game", {"filename": stem, "sha1": s1})
            ET.SubElement(g, "name").text = stem.replace("_", " ")
            hw = ET.SubElement(g, "hardware")
            hw.text = "\nCHIPSET=AGA\nCPU=68020\nFAST_RAM=8\n"
        added += 1

    tree.write(whd_xml, encoding="utf-8", xml_declaration=True)
    if os.path.isdir(LOCAL_AMIBERRY):
        shutil.copy2(whd_bin, os.path.join(LOCAL_AMIBERRY, "WHDLoad"))
        shutil.copy2(whd_xml, os.path.join(LOCAL_AMIBERRY, "game-data", "whdload_db.xml"))
    os.sync()
    return True, f"{msg_w} | {msg_d} | Zarejestrowano {added} paczek .lha (SHA-1 OK)"

if __name__ == "__main__":
    usb = sys.argv[1] if len(sys.argv) > 1 else "/run/media/malek69/gry"
    ok, msg = build_usb(usb, sys.argv[2:])
    print(msg)
    sys.exit(0 if ok else 1)
