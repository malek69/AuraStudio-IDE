import os, shutil, struct, tempfile, subprocess

def audit_slave_hunk(fp):
    data = open(fp, "rb").read()
    if len(data) < 28 or struct.unpack(">I", data[:4])[0] != 0x3F3: return False, False
    pos = 20 + struct.unpack(">I", data[8:12])[0] * 4
    reloc = mvc = False
    while pos + 4 <= len(data):
        ht = struct.unpack(">I", data[pos:pos+4])[0] & 0x1FFFFFFF; pos += 4
        if ht == 0x3F2: continue
        if ht in (0x3E9, 0x3EA):
            if pos + 4 > len(data): break
            sz = struct.unpack(">I", data[pos:pos+4])[0] * 4; pos += 4
            code = data[pos:pos+sz]; pos += sz
            if ht == 0x3E9:
                for i in range(0, len(code) - 1, 2):
                    if struct.unpack(">H", code[i:i+2])[0] in (0x4E7A, 0x4E7B): mvc = True
        elif ht == 0x3EB: pos += 4
        elif ht == 0x3EC:
            reloc = True
            while pos + 4 <= len(data):
                cnt = struct.unpack(">I", data[pos:pos+4])[0]; pos += 4
                if cnt == 0: break
                pos += 4 + cnt * 4
        elif ht == 0x3F0:
            while pos + 4 <= len(data):
                nl = struct.unpack(">I", data[pos:pos+4])[0]; pos += 4
                if nl == 0: break
                pos += nl * 4 + 4
        else: break
    return reloc, mvc

def inspect_archive(art):
    if art.lower().endswith(".hdf"):
        sz = os.path.getsize(art) / 1048576
        warns = []
        raw = open(art, "rb").read()
        if raw[:4] not in (b"RDSK", b"DOS\x01"):
            warns.append("BLAD HDF: Brak sygnatury dysku RDB (RDSK) lub FFS (DOS\\1)!")
        has_ss = b"stack 65536" in raw.lower() or b"startup-sequence" in raw.lower()
        if not has_ss:
            warns.append("UWAGA HDF: Brak S/startup-sequence lub stack 65536!")
        unp = 0.0; exe_ok = False; pos = 0
        while True:
            idx = raw.find(b"\x00\x00\x03\xf3\x00\x00\x00\x00", pos)
            if idx < 0: break
            pos = idx + 8
            if idx + 20 <= len(raw):
                cnt, f_h, l_h = struct.unpack(">III", raw[idx+8:idx+20])
                if 1 <= cnt <= 32 and f_h == 0 and l_h == cnt - 1 and idx + 20 + cnt * 4 <= len(raw):
                    hs = [struct.unpack(">I", raw[idx+20+k*4:idx+24+k*4])[0] for k in range(cnt)]
                    fast_b = sum((h & 0x3FFFFFFF) * 4 for h in hs if (h >> 30) != 1)
                    if fast_b > 0:
                        unp = max(unp, fast_b / 1048576); exe_ok = True
        if not exe_ok:
            warns.append("BLAD HDF: Brak poprawnego pliku wykonywalnego Amiga HUNK!"); unp = min(sz, 4.0)
        if unp > 7.5: warns.append(f"BLAD: Rozmiar Fast RAM {unp:.2f} MB > 7.5 MB!")
        return sz, unp, warns, exe_ok, has_ss
    return _inspect_archive_orig(art)
def _inspect_archive_orig(art):
    sz = os.path.getsize(art) / 1048576
    warns, unp, slaves, infos, has_ss1, sl_ok = [], sz, [], set(), False, True
    if art.lower().endswith(".lha"):
        tmp = tempfile.mkdtemp(prefix="aura_audit_")
        subprocess.run(["lha", "x", "-q", art], cwd=tmp, check=False); tb = 0
        for r, _, fs in os.walk(tmp):
            for f in fs:
                fp = os.path.join(r, f); tb += os.path.getsize(fp); rel = os.path.relpath(fp, tmp).lower()
                if rel == "s/startup-sequence": has_ss1 = True
                if rel.endswith(".slave"): slaves.append(fp)
                if rel.endswith(".info"): infos.add(rel[:-5])
        unp = max([os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(tmp) for f in fs if not f.endswith((".adp", ".pak", ".bin", ".msh", ".raw"))], default=tb) / 1048576
        if has_ss1: warns.append("BLAD WHDLoad: Paczka zawiera S/startup-sequence!")
        if not slaves: warns.append("BLAD WHDLoad: Brak pliku .slave!")
        for sl in slaves:
            if os.path.relpath(sl, tmp).lower()[:-6] not in infos:
                warns.append(f"BLAD WHDBoot: Brak ikony {os.path.basename(sl)[:-6]}.info!")
            reloc, mvc = audit_slave_hunk(sl)
            if reloc: warns.append(f"BLAD: {os.path.basename(sl)} zawiera HUNK_RELOC32!"); sl_ok = False
            if mvc: warns.append(f"UWAGA: {os.path.basename(sl)} zawiera movec w HUNK_CODE!"); sl_ok = False
        shutil.rmtree(tmp, ignore_errors=True)
    if unp > 7.5: warns.append(f"BLAD: Rozmiar {unp:.2f} MB > 7.5 MB ExpMem!")
    elif unp > 6.8: warns.append(f"UWAGA: Rozmiar {unp:.2f} MB blisko 7.5 MB!")
    return sz, unp, warns, bool(slaves) and sl_ok, has_ss1

def full_telemetry_report(art, pdir=""):
    sz, unp, warns, sl_ok, has_ss1 = inspect_archive(art)
    lines = [f"AUDYT XXI WIEKU: {os.path.basename(art)} ({sz:.2f} -> {unp:.2f} MB)"]
    if pdir:
        cop = os.path.join(pdir, "tools", "code_cop.py")
        if os.path.isfile(cop):
            r = subprocess.run(["python3", cop], cwd=pdir, capture_output=True, text=True)
            out = (r.stdout + r.stderr).strip().splitlines()
            lines.append("CODE_COP: " + (out[-1] if out else "OK"))
    lines.append("STATUS: " + ("OK - 100% ZGODNE Z THEA1200!" if not warns else " | ".join(warns)))
    return sz, unp, warns, sl_ok, has_ss1, "\n".join(lines)
