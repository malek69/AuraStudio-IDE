import importlib
from modules import emu_audit as _ea
import os, json, shlex, shutil
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton,
    QCheckBox, QLineEdit, QTextEdit, QFileDialog, QInputDialog, QMessageBox, QSizePolicy
)
from modules.emu_profiles import PROFILES, ARCH_RULES
from modules.emu_audit import inspect_archive

class EmuMatrixPane(QWidget):
    def __init__(self, get_pdir_fn, run_cmd_fn, parent=None):
        super().__init__(parent)
        self.get_pdir, self.run_cmd = get_pdir_fn, run_cmd_fn
        lay = QVBoxLayout(self); lay.setContentsMargins(4, 4, 4, 4); lay.setSpacing(4)

        r_pkg = QHBoxLayout(); r_pkg.setSpacing(4)
        self.pkg_box = QComboBox(); self.pkg_box.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.pkg_box.currentIndexChanged.connect(lambda _: self.run_arch_audit() if self.chk_aud.isChecked() else None)
        _pr = QPushButton("↻"); _pr.setFixedWidth(34); _pr.setStyleSheet("padding:2px;font-weight:bold;")
        _pr.clicked.connect(lambda: (self.refresh_pkg_list(), self.run_arch_audit()))
        r_pkg.addWidget(QLabel("Paczka:")); r_pkg.addWidget(self.pkg_box, 1); r_pkg.addWidget(_pr); lay.addLayout(r_pkg)

        r1 = QHBoxLayout(); r1.setSpacing(4)
        self.prof_box = QComboBox(); self.prof_box.addItems(list(self.get_all_profiles().keys()))
        self.prof_box.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.prof_box.currentTextChanged.connect(self._on_prof)
        bs = QPushButton("Zapisz"); bs.clicked.connect(self.save_template)
        bd = QPushButton("Usuń"); bd.clicked.connect(self.delete_template)
        r1.addWidget(QLabel("Szablon:")); r1.addWidget(self.prof_box, 1); r1.addWidget(bs); r1.addWidget(bd); lay.addLayout(r1)

        r_hw = QHBoxLayout(); r_hw.setSpacing(3)
        self.emu_btns, self.cpu_btns = {}, {}
        for eid, elbl in [("amiberry", "Amiberry"), ("fsuae", "FS-UAE"), ("retroarch", "RetroArch"), ("custom", "Własny")]:
            b = QPushButton(elbl); b.setCheckable(True); b.setStyleSheet("QPushButton{padding:3px 6px;font-size:11px;background:#0f172a;color:#94a3b8;border:1px solid #1e293b;border-radius:4px;} QPushButton:checked{background:#1d4ed8;color:#ffffff;border:1px solid #60a5fa;font-weight:bold;}")
            b.clicked.connect(lambda _, x=eid: self._pick_emu(x)); self.emu_btns[eid] = b; r_hw.addWidget(b)
        r_hw.addSpacing(6)
        for cid in ["68020", "68030", "68040", "68060"]:
            b = QPushButton(cid); b.setCheckable(True); b.setStyleSheet("QPushButton{padding:3px 6px;font-size:11px;background:#0f172a;color:#94a3b8;border:1px solid #1e293b;border-radius:4px;} QPushButton:checked{background:#1d4ed8;color:#ffffff;border:1px solid #60a5fa;font-weight:bold;}")
            b.clicked.connect(lambda _, x=cid: self._pick_cpu(x)); self.cpu_btns[cid] = b; r_hw.addWidget(b)
        r_hw.addStretch(1); lay.addLayout(r_hw)

        r2 = QHBoxLayout(); r2.setSpacing(3)
        self.ram_box = QComboBox(); self.ram_box.addItems(["4096", "8192", "16384", "32768", "65536"]); self.ram_box.hide()
        self.ram_btns = {}
        r2.addWidget(QLabel("Fast RAM:"))
        for rkb, rlbl in [("4096","4 MB"), ("8192","8 MB"), ("16384","16 MB"), ("32768","32 MB"), ("65536","64 MB")]:
            rb = QPushButton(rlbl); rb.setCheckable(True); rb.setStyleSheet("QPushButton{padding:3px 7px;font-size:11px;background:#0f172a;color:#94a3b8;border:1px solid #1e293b;border-radius:4px;} QPushButton:checked{background:#1d4ed8;color:#ffffff;border:1px solid #60a5fa;font-weight:bold;}")
            rb.clicked.connect(lambda _, x=rkb: self._pick_ram(x)); self.ram_btns[rkb] = rb; r2.addWidget(rb)
        r2.addSpacing(6)
        self.chk_jit = QCheckBox("JIT"); self.chk_jit.stateChanged.connect(lambda _: self.on_change() if hasattr(self, "on_change") else None); self.chk_fs = QCheckBox("FS"); self.chk_aud = QCheckBox("Audyt"); self.chk_aud.setChecked(True)
        r2.addWidget(self.chk_jit); r2.addWidget(self.chk_fs); r2.addWidget(self.chk_aud); r2.addStretch(1)


        r3 = QHBoxLayout(); r3.setSpacing(4)
        self.extra_inp = QLineEdit(); self.extra_inp.setPlaceholderText("Dodatkowe flagi emulatora...")
        r3.addWidget(QLabel("Flagi:")); r3.addWidget(self.extra_inp, 1)
        mid = QHBoxLayout(); mid.setSpacing(8); lc = QVBoxLayout(); lc.setSpacing(4); lc.addLayout(r2); lc.addLayout(r3)
        rc = QVBoxLayout(); rc.setSpacing(4)
        b2 = QPushButton("▶ Uruchom Test"); b2.setCursor(Qt.CursorShape.PointingHandCursor); b2.setStyleSheet("QPushButton{background:#15803d;color:white;font-weight:bold;padding:6px 14px;border-radius:4px;border:1px solid #22c55e;} QPushButton:hover{background:#16a34a;border:1px solid #86efac;} QPushButton:pressed{background:#14532d;}"); b2.clicked.connect(self.launch_selected_test); rc.addWidget(b2)
        rs = QHBoxLayout(); rs.setSpacing(4); b0 = QPushButton("USB .lha"); b0.clicked.connect(self.convert_lha_dialog); b1 = QPushButton("Sprawdź"); b1.clicked.connect(self.run_arch_audit); rs.addWidget(b0); rs.addWidget(b1); rc.addLayout(rs)
        mid.addLayout(lc, 1); mid.addLayout(rc); lay.addLayout(mid)

        cards = QHBoxLayout(); cards.setSpacing(4); self.badges = {}
        for k, t in [("art", "OBRAZ .HDF"), ("mem", "FAST <=7.5M"), ("slave", "HUNK EXE"), ("whd", "STARTUP FFS")]:
            lbl = QLabel(f"{t}: BRAK"); lbl.setFixedHeight(22); lbl.setAlignment(Qt.AlignmentFlag.AlignCenter); self.badges[k] = lbl; cards.addWidget(lbl, 1)
        lay.addLayout(cards)

        self.info_box = QTextEdit(); self.info_box.setReadOnly(True); self.info_box.setMinimumHeight(45)
        self.info_box.setStyleSheet("background:#060b19;color:#cbd5e1;border:1px solid #1e293b;font-family:Monospace;font-size:11px;padding:4px;border-radius:4px;")
        lay.addWidget(self.info_box, 1); self._on_prof(self.prof_box.currentText())

    def _cfg_path(self): return os.path.expanduser("~/.aurastudio/config.json")
    def _cfg(self, key, default):
        fp = self._cfg_path()
        try: return json.load(open(fp, encoding="utf-8")).get(key) or default if os.path.isfile(fp) else default
        except Exception: return default

    def get_all_profiles(self):
        out = dict(PROFILES)
        for name, it in self._cfg("custom_emus", {}).items():
            out[name] = (it.get("emu", "custom"), it.get("cpu", "68040"), bool(it.get("jit", True)), str(it.get("fast", "16384")), it.get("cmd", ""))
        return out

    def _pick_emu(self, eid):
        self._cur_emu = eid
        for k, b in self.emu_btns.items(): b.setChecked(k == eid)
        self.refresh_pkg_list(eid in ("amiberry", "retroarch"))
        if hasattr(self, "on_change"): self.on_change()
    def _pick_ram(self, rkb):
        self.ram_box.setCurrentText(rkb)
        for k, b in self.ram_btns.items(): b.setChecked(k == rkb)
        if hasattr(self, "on_change"): self.on_change()
    def _pick_cpu(self, cid):
        self._cur_cpu = cid
        for k, b in self.cpu_btns.items(): b.setChecked(k == cid)
        if hasattr(self, "on_change"): self.on_change()
    def _on_prof(self, name):
        p = self.get_all_profiles().get(name)
        if not p: return
        emu, cpu, jit_b, fast, extra = p
        self._pick_emu(emu if emu in self.emu_btns else "custom")
        self._pick_cpu(cpu if cpu in self.cpu_btns else "68040")
        self._pick_ram(str(fast))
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
        self.badges[key].setStyleSheet(f"background:{bg};color:{fg};border:1px solid {bd};border-radius:4px;padding:2px 4px;font-weight:bold;font-size:10px;")

    def _list_artifacts(self, pdir):
        rdir = os.path.join(pdir, "releases") if pdir else ""
        if not os.path.isdir(rdir): return []
        files = [os.path.join(rdir, f) for f in os.listdir(rdir) if f.lower().endswith((".lha", ".zip", ".hdf"))]
        files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        return files

    def refresh_pkg_list(self, prefer_lha=None):
        files = self._list_artifacts(self.get_pdir()); cur = self.pkg_box.currentData()
        self.pkg_box.blockSignals(True); self.pkg_box.clear()
        for f in files: self.pkg_box.addItem(f"{os.path.basename(f)} ({os.path.getsize(f)/1048576:.2f} MB)", f)
        idx = next((i for i, f in enumerate(files) if cur and f == cur), -1)
        if idx == -1 and prefer_lha is not None:
            idx = next((i for i, f in enumerate(files) if f.lower().endswith(".hdf")), -1)
        if idx >= 0: self.pkg_box.setCurrentIndex(idx)
        self.pkg_box.blockSignals(False)
        if self.chk_aud.isChecked() and self.pkg_box.count() > 0: self.run_arch_audit()

    def _get_selected_artifact(self, pdir, prefer_lha=True):
        if self.pkg_box.count() == 0: self.refresh_pkg_list(prefer_lha)
        d = self.pkg_box.currentData()
        return d if (d and os.path.exists(d)) else None

    def run_arch_audit(self):
        importlib.reload(_ea)
        art = self._get_selected_artifact(self.get_pdir(), True)
        if not art:
            for k, t in [("art", "OBRAZ .HDF"), ("mem", "FAST <=7.5M"), ("slave", "HUNK EXE"), ("whd", "STARTUP FFS")]: self._set_badge(k, t, "BRAK", "idle")
            return
        sz, unp, warns, sl_ok, has_ss1, rep = _ea.full_telemetry_report(art, self.get_pdir())
        self._set_badge("art", "OBRAZ .HDF", f"{os.path.basename(art)} ({sz:.1f}M)", "ok")
        if art.lower().endswith(".lha"):
            self._set_badge("slave", ".SLAVE HUNK", "CZYSTY" if sl_ok else "BLAD", "ok" if sl_ok else "err")
            self._set_badge("whd", "WHDBOOT", "BRAK SS1" if not has_ss1 else "MA SS1!", "ok" if not has_ss1 else "err")
        elif art.lower().endswith(".hdf"):
            self._set_badge("slave", "HUNK EXE", "OK" if sl_ok else "BLAD", "ok" if sl_ok else "err"); self._set_badge("whd", "STARTUP FFS", "DOS\\1 + SS1" if has_ss1 else "BRAK SS1", "ok" if has_ss1 else "warn")
        else:
            self._set_badge("slave", ".SLAVE HUNK", "TRYB ZIP", "idle"); self._set_badge("whd", "WHDBOOT", "TRYB ZIP", "idle")
        self._set_badge("mem", "FAST <=7.5M", f"{unp:.2f} MB", "err" if unp > 7.5 else ("warn" if unp > 6.8 else "ok"))
        st = "OK - 100% zgodne z THEA1200!" if not warns else "\n".join(warns)
        self.info_box.setPlainText(rep + "\n" + ARCH_RULES)

    def launch_selected_test(self):
        if self.chk_aud.isChecked():
            self.run_arch_audit()
            if "BLAD" in self.info_box.toPlainText(): return
        emu = getattr(self, "_cur_emu", "amiberry"); cpu = getattr(self, "_cur_cpu", "68040")
        jit = "1" if self.chk_jit.isChecked() else "0"; fast = self.ram_box.currentText(); extra = self.extra_inp.text().strip()
        art = self._get_selected_artifact(self.get_pdir(), emu in ("amiberry", "retroarch"))
        if not art: self.info_box.setPlainText("Brak pliku .lha/.zip do uruchomienia."); return
        q = shlex.quote(art)
        if emu == "custom": self.run_cmd(extra.replace("{art}", q) if "{art}" in extra else f"{extra} {q}")
        elif emu == "amiberry":
            home = os.path.expanduser("~"); usb = self._cfg("usb_mount_base", f"/run/media/{os.environ.get('USER', 'user')}")
            fs = f"--filesystem={home}" + (f" --filesystem={usb}" if os.path.isdir(usb) else "")
            c = self._cfg("cmd_amiberry", "amiberry" if shutil.which("amiberry") else f"flatpak run {fs} com.blitterstudio.amiberry")
            gs = "-G" if self.chk_fs.isChecked() else ""
            jit_s = "-s cachesize=8192 -s compfpu=true" if self.chk_jit.isChecked() else "-s cachesize=0"
            fpu_s = "-s fpu_model=68040" if cpu in ("68040", "68060") else "-s fpu_model=none"
            clean_ex = extra.replace("--autoload {art}", "").replace("{art}", "").strip()
            if art.lower().endswith(".hdf"):
                ks_cands = [
                    os.path.expanduser("~/Amiberry/ROMs/kick31.rom"),
                    os.path.expanduser("~/Amiberry/ROMs/AmigaVision.rom"),
                    os.path.expanduser("~/Dokumenty/FS-UAE/Kickstarts/AmigaVision.rom"),
                    os.path.expanduser("~/.config/retroarch/saves/fsuae/Kickstarts/amiga-os-310-a1200.rom"),
                ]
                ks_f = next((p for p in ks_cands if os.path.isfile(p)), "")
                uae_p = os.path.expanduser("~/.aura_hdf.uae")
                fast_mb = int(fast) // 1024
                z2_mb = min(fast_mb, 8)
                z3_mb = max(0, fast_mb - 8) if fast_mb > 8 else 0
                with open(uae_p, "w", encoding="utf-8") as uf:
                    uf.write(
                        f"use_gui=no\n"
                        f"chipset=aga\n"
                        f"chipmem_size=4\n"
                        f"fastmem_size={z2_mb}\n"
                        f"z3mem_size={z3_mb}\n"
                        f"cpu_24bit_addressing=false\n"
                        f"cpu_model={cpu}\n"
                        f"cpu_speed=max\n"
                        f"immediate_blits=true\n"
                        f"fast_copper=true\n"
                        f"ntsc=false\n"
                        f"gfx_lace=false\n"
                        f"gfx_linemode=double\n"
                        f"gfx_deinterlace=true\n"
                        f"gfx_resolution=hires\n"
                        f"gfx_width_windowed=640\n"
                        f"gfx_height_windowed=480\n"
                        f"joyport0=mouse\n"
                        f"joyport1=joy1\n"
                    )
                    if cpu in ("68040", "68060"):
                        uf.write("fpu_model=68040\n")
                    if self.chk_jit.isChecked():
                        uf.write("cachesize=8192\ncomp_trustbyte=indirect\ncompfpu=true\n")
                    if ks_f:
                        uf.write(f"kickstart_rom_file={ks_f}\n")
                    uf.write(
                        f"hardfile2=rw,DH0:{art},0,0,0,512,0,,uae0\n"
                        f"uaehf0=hdf,rw,DH0:{art},0,0,0,512,0,,uae0\n"
                    )
                self.run_cmd(f"{c} --config {uae_p} {clean_ex} {gs} --log 2>&1 | grep --line-buffered -E 'BEAMCON0|COP=|RES ->|PAL mode|AUD0|WHD|Abort|Exception|Error|TRAP|Guru|Illegal|relocate|Kickstart|Boot|PC='".strip())
            else:
                self.run_cmd(f"{c} --autoload {q} -s chipset=aga -s chipmem_size=4 -s fastmem_size={int(fast)//1024} -s z3mem_size=0 -s cpu_24bit_addressing=false -s cpu_model={cpu} {fpu_s} {jit_s} {clean_ex} {gs} --log 2>&1 | grep --line-buffered -E 'BEAMCON0|COP=|RES ->|PAL mode|AUD0|WHD|Abort|Exception|Error|TRAP|Guru|Illegal|relocate|Kickstart|Boot|PC='".strip())
        elif emu == "retroarch": self.run_cmd(f"{self._cfg('cmd_retroarch', 'retroarch')} -L puae_libretro.so {q}")
        else:
            c = self._cfg("cmd_fsuae", "fs-uae"); z3 = "--zorro_iii_memory=32768" if fast == "32768" else ""; fmem = "8192" if fast == "32768" else fast
            fs_fl = "--fullscreen=1" if self.chk_fs.isChecked() else ""
            if art.lower().endswith(".hdf"):
                self.run_cmd(f"{c} --amiga_model=A1200 --cpu={cpu} --jit_compiler={jit} --chip_memory=2048 --fast_memory={fmem} {z3} {fs_fl} --floppy_drive_0_sounds=0 --stdout=1 --hard_drive_0={q} 2>&1")
            else:
                ext_cmd = f"unzip -q {q} -d /tmp/aura_test_emu" if art.lower().endswith(".zip") else f"mkdir -p /tmp/aura_test_emu/S && (cd /tmp/aura_test_emu && lha x -q {q}) && printf 'VECTOR_ENGINE\\n' > /tmp/aura_test_emu/S/startup-sequence"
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
            usb_msg = f"\n[USB {sticks}] {build_usb(sticks, [out_lha])}" if sticks else ""
            self.info_box.setPlainText(f"[KONWERSJA THEA1200 OK]\nPlik: {out_lha}{usb_msg}\nSHA-1: {sha1}\nSzczegoly: {', '.join(notes)}")
        except Exception as ex:
            self.info_box.setPlainText(f"[BLAD KONWERSJI] {ex}")
