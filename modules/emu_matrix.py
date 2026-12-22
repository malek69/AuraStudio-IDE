import struct, tempfile
import os, json, shlex, shutil, subprocess
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QSizePolicy, QButtonGroup, QPushButton, QTextEdit, QCheckBox, QLineEdit, QInputDialog, QMessageBox, QFileDialog)

PROFILES = {
    "THEA1200 v1.0.5 Standard (Amiberry 68040 JIT)": ("amiberry", "68040", True, "8192", "-s cpu_speed=max -s immediate_blits=true"),
    "A1200 Stock 14MHz Cycle-Exact (Amiberry)": ("amiberry", "68020", False, "8192", "-s cpu_speed=real -s cpu_cycle_exact=true -s blitter_cycle_exact=true"),
    "A1200 Blizzard 1230 68030 50MHz (Amiberry)": ("amiberry", "68030", False, "8192", "-s cpu_multiplier=4 -s immediate_blits=true"),
    "A1200 Turbo 68030 JIT (FS-UAE .zip)": ("fsuae", "68030", True, "8192", "--amiga_model=A1200"),
    "A1200 Baremetal 68020 (FS-UAE .zip)": ("fsuae", "68020", False, "4096", "--amiga_model=A1200 --accuracy=1"),
    "RetroArch PUAE (WHDLoad .lha)": ("retroarch", "68020", False, "8192", "-L puae_libretro.so {art}"),
}
ARCH_RULES = "THEA1200 v1.0.5 (Amiberry Lite 5.8.10, exFAT, bez wymogu Games/): Chip RAM 2MB | ExpMem <= 7.5MB ($00780000) | .slave bez HUNK_RELOC32 i movec | .lha bez S/startup-sequence | .zip z S/startup-sequence"

class EmuMatrixPa    def __init__(self, get_pdir_fn, run_cmd_fn, parent=None):
        super().__init__(parent)
        self.get_pdir, self.run_cmd = get_pdir_fn, run_cmd_fn
        lay = QVBoxLayout(self); lay.setContentsMargins(4, 4, 4, 4); lay.setSpacing(4)

        # Wiersz 1: Paczka z releases/
        r_pkg = QHBoxLayout(); r_pkg.setSpacing(4)
        _pl = QLabel("Paczka:"); _pl.setStyleSheet("color:#9aa4b2;font-weight:bold;")
        self.pkg_box = QComboBox(); self.pkg_box.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.pkg_box.currentIndexChanged.connect(lambda _: self.run_arch_audit() if hasattr(self, "chk_aud") and self.chk_aud.isChecked() else None)
        _pr = QPushButton("↻"); _pr.setToolTip("Odśwież listę paczek z releases/"); _pr.setFixedWidth(34); _pr.setStyleSheet("padding:2px;font-weight:bold;")
        _pr.clicked.connect(lambda: (self.refresh_pkg_list(), self.run_arch_audit()))
        r_pkg.addWidget(_pl); r_pkg.addWidget(self.pkg_box, 1); r_pkg.addWidget(_pr)
        lay.addLayout(r_pkg)

        # Wiersz 2: Szablon sprzetowy
        r1 = QHBoxLayout(); r1.setSpacing(4)
        self.prof_box = QComboBox(); self.prof_box.addItems(list(self.get_all_profiles().keys()))
        self.prof_box.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.prof_box.currentTextChanged.connect(self._on_prof)
        bs = QPushButton("Zapisz"); bs.setToolTip("Zapisz własny szablon"); bs.clicked.connect(self.save_template)
        bd = QPushButton("Usuń"); bd.setToolTip("Usuń wybrany szablon"); bd.clicked.connect(self.delete_template)
        r1.addWidget(QLabel("Szablon:")); r1.addWidget(self.prof_box, 1); r1.addWidget(bs); r1.addWidget(bd)
        lay.addLayout(r1)

        # Wiersz 3: Emulator + CPU w jednym zwartym pasku
        r_hw = QHBoxLayout(); r_hw.setSpacing(3)
        self.emu_btns = {}
        for eid, elbl in [("amiberry", "Amiberry"), ("fsuae", "FS-UAE"), ("retroarch", "RetroArch"), ("custom", "Własny")]:
            b = QPushButton(elbl); b.setCheckable(True); b.setStyleSheet("padding:3px 6px;font-size:11px;")
            b.clicked.connect(lambda _, x=eid: self._pick_emu(x)); self.emu_btns[eid] = b; r_hw.addWidget(b)
        r_hw.addSpacing(6)
        self.cpu_btns = {}
        for cid in ["68020", "68030", "68040", "68060"]:
            b = QPushButton(cid); b.setCheckable(True); b.setStyleSheet("padding:3px 5px;font-size:11px;")
            b.clicked.connect(lambda _, x=cid: self._pick_cpu(x)); self.cpu_btns[cid] = b; r_hw.addWidget(b)
        r_hw.addStretch(1)
        lay.addLayout(r_hw)

        # Wiersz 4: RAM, JIT, FS, Audyt + glowne przyciski akcji
        r2 = QHBoxLayout(); r2.setSpacing(4)
        self.ram_box = QComboBox(); self.ram_box.addItems(["4096", "8192", "16384", "32768"])
        self.chk_jit = QCheckBox("JIT"); self.chk_fs = QCheckBox("FS"); self.chk_fs.setToolTip("Fullscreen")
        self.chk_aud = QCheckBox("Audyt"); self.chk_aud.setChecked(True)
        b0 = QPushButton("USB .lha"); b0.setToolTip("Konwertuj .lha -> THEA1200 USB"); b0.clicked.connect(self.convert_lha_dialog)
        b1 = QPushButton("Sprawdź"); b1.setToolTip("Audyt zgodności THEA1200"); b1.clicked.connect(self.run_arch_audit)
        b2 = QPushButton("▶ Uruchom Test"); b2.setStyleSheet("background:#15803d;color:white;font-weight:bold;padding:4px 10px;"); b2.clicked.connect(self.launch_selected_test)
        r2.addWidget(QLabel("Fast:")); r2.addWidget(self.ram_box); r2.addWidget(self.chk_jit); r2.addWidget(self.chk_fs); r2.addWidget(self.chk_aud)
        r2.addStretch(1); r2.addWidget(b0); r2.addWidget(b1); r2.addWidget(b2)
        lay.addLayout(r2)

        # Wiersz 5: Opcje dodatkowe + 4 zwarte kafelki statusu
        r3 = QHBoxLayout(); r3.setSpacing(4)
        self.extra_inp = QLineEdit(); self.extra_inp.setPlaceholderText("Dodatkowe flagi emulatora...")
        r3.addWidget(QLabel("Flagi:")); r3.addWidget(self.extra_inp, 1)
        lay.addLayout(r3)

        cards = QHBoxLayout(); cards.setSpacing(4); self.badges = {}
        for k, t in [("art", "PACZKA"), ("mem", "EXPMEM <=7.5M"), ("slave", ".SLAVE HUNK"), ("whd", "WHDBOOT")]:
            lbl = QLabel(f"{t}: BRAK"); lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.badges[k] = lbl; cards.addWidget(lbl, 1)
        lay.addLayout(cards)

        self.info_box = QTextEdit(); self.info_box.setReadOnly(True); self.info_box.setMinimumHeight(24); self.info_box.setMaximumHeight(54)
        self.info_box.setStyleSheet("background:#060b19;color:#cbd5e1;border:1px solid #1e293b;font-family:Monospace;font-size:11px;padding:4px;border-radius:4px;")
        lay.addWidget(self.info_box); self._on_prof(self.prof_box.currentText())

rentText())

    def _cfg_path(self): return os.path.expanduser("~/.aurastudio/config.json")
    def _cfg(self, key, default):
        fp = self._cfg_path()
        if os.path.isfile(fp):
            try: return json.load(open(fp, encoding="utf-8")).get(key) or default
            except Exception: pass
        return default

    def get_all_profiles(self):
        out = dict(PROFILES)
        for name, it in self._cfg("custom_emus", {}).items():
            out[name] = (it.get("emu", "custom"), it.get("cpu", "68040"), bool(it.get("jit", True)), str(it.get("fast", "16384")), it.get("cmd", ""))
        return out

    def _pick_emu(self, eid):
        self._cur_emu = eid
        for k, b in self.emu_btns.items(): b.setChecked(k == eid)
    def _pick_cpu(self, cid):
        self._cur_cpu = cid
        for k, b in self.cpu_btns.items(): b.setChecked(k == cid)
    def _on_prof(self, name):
        p = self.get_all_profiles().get(name)
        if not p: return
        emu, cpu, jit_b, fast, extra = p
        self._pick_emu(emu if emu in self.emu_btns else "custom")
        self._pick_cpu(cpu if cpu in self.cpu_btns else "68040")
        if self.ram_box.findText(str(fast)) >= 0: self.ram_box.setCurrentText(str(fast))
        self.chk_jit.setChecked(bool(jit_b)); self.chk_fs.setChecked("-G" in extra or "--fullscreen" in extra)
        self.extra_inp.setText(extra); self.info_box.setPlainText(f"[SZABLON] {name}\nEmu: {emu} | CPU: {cpu} | Fast: {fast} KB | JIT: {jit_b}\n\n{ARCH_RULES}")

    def save_template(self):
        name, ok = QInputDialog.getText(self, "Szablon Emu", "Nazwa nowego szablonu:")
        if not ok or not name.strip(): return
        fp = self._cfg_path(); os.makedirs(os.path.dirname(fp), exist_ok=True)
        cfg = json.load(open(fp, encoding="utf-8")) if os.path.isfile(fp) else {}
        cfg.setdefault("custom_emus", {})[name.strip()] = {"emu": getattr(self, "_cur_emu", "amiberry"), "cpu": getattr(self, "_cur_cpu", "68040"), "jit": self.chk_jit.isChecked(), "fast": self.ram_box.currentText(), "cmd": self.extra_inp.text().strip()}
        with open(fp, "w", encoding="utf-8") as f: json.dump(cfg, f, indent=2, ensure_ascii=False)
        self.prof_box.clear(); self.prof_box.addItems(list(self.get_all_profiles().keys())); self.prof_box.setCurrentText(name.strip())

    def delete_template(self):
        name = self.prof_box.currentText()
        if name in PROFILES: QMessageBox.information(self, "Szablony", "Nie mozna usunac wbudowanego szablonu."); return
        fp = self._cfg_path()
        if os.path.isfile(fp):
            cfg = json.load(open(fp, encoding="utf-8")); cfg.get("custom_emus", {}).pop(name, None)
            with open(fp, "w", encoding="utf-8") as f: json.dump(cfg, f, indent=2, ensure_ascii=False)
        self.prof_box.clear(); self.prof_box.addItems(list(self.get_all_profiles().keys()))

    def _set_badge(self, key, title, val, st="ok"):
        cols = {"ok": ("#052e16", "#4ade80", "#166534"), "warn": ("#422006", "#facc15", "#854d0e"), "err": ("#450a0a", "#f87171", "#991b1b"), "idle": ("#0f172a", "#94a3b8", "#1e293b")}
        bg, fg, bd = cols.get(st, cols["idle"]); self.badges[key].setText(f"{title}: {val}")
        self.badges[key].setStyleSheet(f"background:{bg};color:{fg};border:1px solid {bd};border-radius:6px;padding:2px 4px;font-weight:bold;font-size:10px;")

    def _find_artifact(self, pdir, want_lha=True):
        if not pdir or not os.path.isdir(pdir): return None
        exts = (".lha",) if want_lha else (".zip", ".lha"); cands = []
        for r, _, fs in os.walk(pdir):
            if ".git" in r: continue
            for f in fs:
                if f.lower().endswith(exts): fp = os.path.join(r, f); cands.append((os.path.getmtime(fp), fp))
        cands.sort(reverse=True); return cands[0][1] if cands else None

    def _find_amulet_bin(self):
        for c in [self._cfg("cmd_amulet", ""), shutil.which("AMULET"), shutil.which("amulet"), os.path.expanduser("~/AMULET/AMULET"), os.path.expanduser("~/AMULET/amulet"), "/opt/amulet/AMULET"]:
            if c and os.path.isfile(c): return c
        return os.path.expanduser("~/AMULET/AMULET")

    def _audit_slave_hunk(self, path):
        with open(path, "rb") as f: d = f.read()
        if len(d) < 20 or struct.unpack(">I", d[:4])[0] != 0x3F3: return (b"\x00\x00\x03\xec" in d, b"\x4e\x7a" in d or b"\x4e\x7b" in d)
        pos = 8; _, first, last = struct.unpack(">III", d[pos:pos+12]); pos += 12 + (last - first + 1) * 4
        reloc = mvc = False
        while pos + 4 <= len(d):
            ht = struct.unpack(">I", d[pos:pos+4])[0] & 0x3FFFFFFF; pos += 4
            if ht in (0x3E9, 0x3EA):
                sz = struct.unpack(">I", d[pos:pos+4])[0] * 4; pos += 4; body = d[pos:pos+sz]; pos += sz
                if ht == 0x3E9 and any(struct.unpack(">H", body[i:i+2])[0] in (0x4E7A, 0x4E7B) for i in range(0, len(body)-1, 2)): mvc = True
            elif ht == 0x3EB: pos += 4
            elif ht == 0x3EC:
                reloc = True
                while pos + 4 <= len(d):
                    cnt = struct.unpack(">I", d[pos:pos+4])[0]; pos += 4
                    if cnt == 0: break
                    pos += 4 + cnt * 4
            elif ht == 0x3F2: continue
            else: break
        return reloc, mvc


    def _list_artifacts(self, pdir):
        if not pdir: return []
        rdir = os.path.join(pdir, "releases")
        if not os.path.isdir(rdir): return []
        files = [os.path.join(rdir, f) for f in os.listdir(rdir) if f.lower().endswith((".lha", ".zip"))]
        files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        return files

    def refresh_pkg_list(self, prefer_lha=None):
        if not hasattr(self, "pkg_box"): return
        pdir = self.get_pdir()
        files = self._list_artifacts(pdir)
        cur = self.pkg_box.currentData()
        self.pkg_box.blockSignals(True)
        self.pkg_box.clear()
        for f in files:
            sz = os.path.getsize(f) / 1048576
            self.pkg_box.addItem(f"{os.path.basename(f)} ({sz:.2f} MB)", f)
        idx = -1
        if prefer_lha is not None:
            ext = ".lha" if prefer_lha else ".zip"
            for i, f in enumerate(files):
                if f.lower().endswith(ext):
                    idx = i; break
        if idx == -1 and cur:
            for i, f in enumerate(files):
                if f == cur:
                    idx = i; break
        if idx >= 0: self.pkg_box.setCurrentIndex(idx)
        self.pkg_box.blockSignals(False)

    def _get_selected_artifact(self, pdir, prefer_lha=True):
        if hasattr(self, "pkg_box"):
            if self.pkg_box.count() == 0:
                self.refresh_pkg_list(prefer_lha)
            d = self.pkg_box.currentData()
            if d and os.path.exists(d):
                return d
        return self._find_artifact(pdir, prefer_lha)

    def run_arch_audit(self):
        pdir = self.get_pdir(); self.refresh_pkg_list() if hasattr(self, 'pkg_box') and self.pkg_box.count() == 0 else None
        art = self._get_selected_artifact(pdir, True) or self._get_selected_artifact(pdir, False)
        if not art:
            for k, t in [("art", "PACZKA"), ("mem", "EXPMEM <=7.5M"), ("slave", ".SLAVE HUNK"), ("whd", "WHDBOOT")]: self._set_badge(k, t, "BRAK", "idle")
            self.info_box.setPlainText(f"Brak paczki .lha/.zip w {pdir}\n\n{ARCH_RULES}"); return
        sz = os.path.getsize(art) / 1048576; warns = []; unp = sz; slaves = []; infos = set(); has_ss1 = False
        self._set_badge("art", "PACZKA", f"{os.path.basename(art)} ({sz:.1f}M)", "ok")
        if art.lower().endswith(".lha"):
            tmp = tempfile.mkdtemp(prefix="aura_audit_")
            subprocess.run(["lha", "x", "-q", art], cwd=tmp, check=False); tb = 0
            for r, _, fs in os.walk(tmp):
                for f in fs:
                    fp = os.path.join(r, f); tb += os.path.getsize(fp); rel = os.path.relpath(fp, tmp).lower()
                    if rel == "s/startup-sequence": has_ss1 = True
                    if rel.endswith(".slave"): slaves.append(fp)
                    if rel.endswith(".info"): infos.add(rel[:-5])
            unp = tb / 1048576
            if has_ss1: warns.append("BLAD WHDLoad: Paczka zawiera S/startup-sequence!")
            if not slaves: warns.append("BLAD WHDLoad: Brak pliku .slave!")
            for sl in slaves:
                if os.path.relpath(sl, tmp).lower()[:-6] not in infos: warns.append(f"BLAD WHDBoot: Brak ikony {os.path.basename(sl)[:-6]}.info!")
            sl_ok = bool(slaves)
            for sl in slaves:
                reloc, mvc = self._audit_slave_hunk(sl)
                if reloc: warns.append(f"BLAD: {os.path.basename(sl)} zawiera HUNK_RELOC32!"); sl_ok = False
                if mvc: warns.append(f"UWAGA: {os.path.basename(sl)} zawiera movec w HUNK_CODE!"); sl_ok = False
            shutil.rmtree(tmp, ignore_errors=True)
            self._set_badge("slave", ".SLAVE HUNK", "CZYSTY" if sl_ok else "BLAD", "ok" if sl_ok else "err")
            self._set_badge("whd", "WHDBOOT", "BRAK SS1" if not has_ss1 else "MA SS1!", "ok" if not has_ss1 else "err")
        else:
            self._set_badge("slave", ".SLAVE HUNK", "TRYB ZIP", "idle"); self._set_badge("whd", "WHDBOOT", "TRYB ZIP", "idle")
        if unp > 7.5: warns.append(f"BLAD: Rozmiar {unp:.2f} MB > 7.5 MB ExpMem (limit THEA1200 v1.0.5)!"); self._set_badge("mem", "EXPMEM <=7.5M", f"{unp:.2f} MB!", "err")
        elif unp > 6.8: warns.append(f"UWAGA: Rozmiar {unp:.2f} MB blisko 7.5 MB!"); self._set_badge("mem", "EXPMEM <=7.5M", f"{unp:.2f} MB", "warn")
        else: self._set_badge("mem", "EXPMEM <=7.5M", f"{unp:.2f} MB OK", "ok")
        st = "OK - 100% zgodne z THEA1200 / A1200!" if not warns else "\n".join(warns)
        self.info_box.setPlainText(f"Audyt: {os.path.basename(art)} ({sz:.2f} MB -> {unp:.2f} MB rozp.)\nWynik: {st}\n\n{ARCH_RULES}")

    def launch_selected_test(self):
        if self.chk_aud.isChecked(): self.run_arch_audit()
        pdir = self.get_pdir(); emu = getattr(self, "_cur_emu", "amiberry"); cpu = getattr(self, "_cur_cpu", "68040")
        jit = "1" if self.chk_jit.isChecked() else "0"; fast = self.ram_box.currentText(); extra = self.extra_inp.text().strip()
        art = self._get_selected_artifact(pdir, emu in ("amiberry", "retroarch"))
        if not art: self.info_box.setPlainText("Brak pliku .lha/.zip do uruchomienia."); return
        q = shlex.quote(art)
        if emu == "custom": self.run_cmd(extra.replace("{art}", q) if "{art}" in extra else f"{extra} {q}")
        elif emu == "amiberry":
            home = os.path.expanduser("~")
            usb = self._cfg("usb_mount_base", f"/run/media/{os.environ.get('USER', 'user')}")
            fs = f"--filesystem={home}" + (f" --filesystem={usb}" if os.path.isdir(usb) else "")
            c = self._cfg("cmd_amiberry", "amiberry" if shutil.which("amiberry") else f"flatpak run {fs} com.blitterstudio.amiberry")
            gs = "-G" if self.chk_fs.isChecked() else ""
            fmb = max(0, int(fast) // 1024) if str(fast).isdigit() else 8
            jit_s = "-s cachesize=8192 -s compfpu=true -s cpu_cycle_exact=false -s cpu_compatible=false -s comp_trustbyte=indirect" if self.chk_jit.isChecked() else "-s cachesize=0"
            fpu_s = "-s fpu_model=68040" if cpu in ("68040", "68060") else "-s fpu_model=none"
            clean_ex = extra.replace("--autoload {art}", "").replace("{art}", "").strip()
            self.run_cmd(f"{c} --autoload {q} -s chipset=aga -s chipmem_size=4 -s z3mem_size=16 -s cpu_model={cpu} {fpu_s} {jit_s} {clean_ex} {gs} --log 2>&1 | grep --line-buffered -E 'RES ->|PAL mode|AUD0|WHD|Abort|Exception|Kickstart|Boot|PC='".strip())
        elif emu == "retroarch": self.run_cmd(f"{self._cfg('cmd_retroarch', 'retroarch')} -L puae_libretro.so {q}")
        else:
            c = shlex.quote(self._find_amulet_bin()) if emu == "amulet" else self._cfg("cmd_fsuae", "fs-uae")
            z3 = "--zorro_iii_memory=32768" if fast == "32768" else ""; fmem = "8192" if fast == "32768" else fast
            fs_fl = "--fullscreen=1" if self.chk_fs.isChecked() else ""
            ext_cmd = f"unzip -q {q} -d /tmp/aura_test_emu" if art.lower().endswith(".zip") else f"mkdir -p /tmp/aura_test_emu/S && (cd /tmp/aura_test_emu && lha x -q {q}) && printf \"cd AstralFrontier_OpenSpace_AGA\\nAstralFrontier\\n\" > /tmp/aura_test_emu/S/startup-sequence"
            self.run_cmd(f"rm -rf /tmp/aura_test_emu && {ext_cmd} && {c} --amiga_model=A1200 --cpu={cpu} --jit_compiler={jit} --chip_memory=2048 --fast_memory={fmem} {z3} {fs_fl} --floppy_drive_0_sounds=0 --hard_drive_0=/tmp/aura_test_emu")

    def convert_lha_dialog(self):
        start_d = os.path.expanduser("~/Downloads") if os.path.isdir(os.path.expanduser("~/Downloads")) else (self.get_pdir() or os.path.expanduser("~"))
        fp, _ = QFileDialog.getOpenFileName(self, "Wybierz paczke .lha / .zip do konwersji na THEA1200", start_d, "Archiwa Amiga (*.lha *.zip)")
        if not fp: return
        try:
            from tools.thea1200_lha_converter import convert_to_thea1200
            out_lha, sha1, notes = convert_to_thea1200(fp)
            from modules.thea1200_deploy import Thea1200Deployer
            from tools.build_thea1200_usb import build_usb
            sticks = Thea1200Deployer().find_usb_sticks()
            usb_msg = ""
            if sticks:
                ok_u, u_res = build_usb(sticks[0], [out_lha])
                usb_msg = f"\n[USB {sticks[0]}] {u_res}"
            self.info_box.setPlainText(f"[KONWERSJA THEA1200 OK]\nPlik: {out_lha}{usb_msg}\nSHA-1: {sha1}\nSzczegoly: {', '.join(notes)}")
        except Exception as ex:
            self.info_box.setPlainText(f"[BLAD KONWERSJI] {ex}")
