#!/usr/bin/env python3
import os, re, sys, struct, shutil, hashlib, tempfile, subprocess

def make_icon(itype, tool, types):
    b = bytearray(78)
    struct.pack_into(">HHII", b, 0, 0xE310, 1, 0, 0)
    struct.pack_into(">HHBBBB", b, 12, 64, 32, 0, 3, 1, 0)
    b[48] = itype
    if tool: struct.pack_into(">I", b, 50, 1)
    if types: struct.pack_into(">I", b, 54, 1)
    struct.pack_into(">iiI", b, 58, -0x80000000, -0x80000000, 4096)
    b += struct.pack(">HHB", 64, 32, 2) + b"\x00" * 512
    if tool:
        tb = tool.encode("latin1") + b"\x00"
        b += struct.pack(">I", len(tb)) + tb
    if types:
        b += struct.pack(">I", (len(types) + 1) * 4)
        for t in types:
            tb = t.encode("latin1") + b"\x00"
            b += struct.pack(">I", len(tb)) + tb
    return bytes(b)

def patch_slave_expmem(slv_path):
    data = bytearray(open(slv_path, "rb").read())
    idx = data.find(b"WHDLOADS")
    if idx >= 8 and idx + 24 <= len(data):
        ws = idx - 8
        exp = struct.unpack(">I", data[ws+0x20:ws+0x24])[0]
        if exp > 0x00780000:
            struct.pack_into(">I", data, ws+0x20, 0x00780000)
            open(slv_path, "wb").write(data)
            return f"ExpMem przyciete {hex(exp)} -> 0x780000"
    return "ExpMem OK"

def convert_to_thea1200(src_path, out_dir=None):
    src_path = os.path.abspath(src_path)
    out_dir = os.path.abspath(out_dir or os.path.dirname(src_path))
    os.makedirs(out_dir, exist_ok=True)
    stem = re.sub(r"[^A-Za-z0-9_]", "", os.path.splitext(os.path.basename(src_path))[0])[:24] or "DemoAGA"
    with tempfile.TemporaryDirectory(prefix="thea_conv_") as td:
        ex = os.path.join(td, "ex"); os.makedirs(ex)
        if src_path.lower().endswith(".zip"): subprocess.run(["unzip", "-q", src_path, "-d", ex], check=True)
        else: subprocess.run(["lha", "x", "-q", src_path], cwd=ex, check=True)
        pkg = os.path.join(td, "pkg"); sub = os.path.join(pkg, stem); os.makedirs(sub)
        entries = [e for e in os.listdir(ex) if not e.lower().endswith(".info")]
        root = os.path.join(ex, entries[0]) if len(entries) == 1 and os.path.isdir(os.path.join(ex, entries[0])) else ex
        for item in os.listdir(root):
            if item.lower() == "s": continue
            s_it, d_it = os.path.join(root, item), os.path.join(sub, item)
            shutil.copytree(s_it, d_it) if os.path.isdir(s_it) else shutil.copy2(s_it, d_it)
        slaves = [f for f in os.listdir(sub) if f.lower().endswith(".slave")]
        notes = []
        if not slaves:
            exes = [f for f in os.listdir(sub) if os.path.isfile(os.path.join(sub, f)) and open(os.path.join(sub, f), "rb").read(4) == b"\x00\x00\x03\xf3"]
            if not exes: raise RuntimeError("Brak .slave ani pliku wykonywalnego Amiga HUNK!")
            ep = os.path.join(sub, exes[0])
            eb = bytearray(open(ep, "rb").read())
            if b"\x4e\x7a\x08\x01\x4e\x73" in eb:
                open(ep, "wb").write(eb.replace(b"\x4e\x7a\x08\x01\x4e\x73", b"\x70\x00\x4e\x75\x4e\x71"))
                notes.append("Usunieto movec vbr (User Mode fix)")
            tpl = os.path.expanduser("~/amiga1200-vector-engine/tools/demo_2d_src/whdload_slave.s")
            s_code = open(tpl).read().format(DEMO_TITLE=stem, DEMO_CREDITS="(THEA1200 v1.0.5)", EXE_NAME=exes[0])
            s_file = os.path.join(td, "auto.s"); open(s_file, "w").write(s_code)
            slv_name = f"{stem}.slave"
            subprocess.run(["vasmm68k_mot", "-m68020", "-Fhunkexe", "-kick1hunks", "-no-opt", "-nosym", s_file, "-o", os.path.join(sub, slv_name)], check=True)
            notes.append(f"Wygenerowano .slave dla {exes[0]}")
        else:
            slv_name = slaves[0]
            notes.append(patch_slave_expmem(os.path.join(sub, slv_name)))
        open(os.path.join(pkg, f"{stem}.info"), "wb").write(make_icon(4, "WHDLoad", (f"SLAVE={slv_name}", "NoMMU")))
        open(os.path.join(sub, f"{slv_name[:-6]}.info"), "wb").write(make_icon(4, "WHDLoad", (f"SLAVE={slv_name}", "NoMMU")))
        out_lha = os.path.join(out_dir, f"{stem}_THEA1200.lha")
        if os.path.exists(out_lha): os.remove(out_lha)
        subprocess.run(["lha", "ao5", "-q", out_lha, stem, f"{stem}.info"], cwd=pkg, check=True)
        sha1 = hashlib.sha1(open(out_lha, "rb").read()).hexdigest()
        return out_lha, sha1, notes

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit("Uzycie: thea1200_lha_converter.py <plik.lha|zip> [katalog_wyj]")
    out, sh, nt = convert_to_thea1200(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(f"OK: {out}\nSHA-1: {sh}\nInfo: {', '.join(nt)}")
