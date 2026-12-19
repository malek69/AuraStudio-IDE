
def inspect_and_fix(src_path, out_dir=None, dry_run=False):
    src_path = os.path.abspath(src_path)
    out_dir = os.path.abspath(out_dir or os.path.dirname(src_path))
    stem = re.sub(r"[^A-Za-z0-9_]", "", os.path.splitext(os.path.basename(src_path))[0])[:24] or "DemoAGA"
    with tempfile.TemporaryDirectory(prefix="thea_fix_") as td:
        ex = os.path.join(td, "ex"); os.makedirs(ex)
        extract_any(src_path, ex)
        tree = [os.path.relpath(os.path.join(r, f), ex) for r, _, fs in os.walk(ex) for f in sorted(fs)]
        if dry_run: return None, None, tree, ["Podglad zawartosci"]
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
            if not exes: raise RuntimeError("Brak pliku .slave ani binarki Amiga HUNK!")
            notes.append(f"Wykryto binarke AmigaDOS: {exes[0]} (uzyj z whdload_slave)")
            slv_name = f"{stem}.slave"
        else:
            slv_name = slaves[0]
            sp = os.path.join(sub, slv_name)
            data = bytearray(open(sp, "rb").read())
            idx = data.find(b"WHDLOADS")
            if idx >= 8:
                exp = struct.unpack(">I", data[idx+24:idx+28])[0]
                if exp > 0x00780000:
                    struct.pack_into(">I", data, idx+24, 0x00780000)
                    open(sp, "wb").write(data)
                    notes.append(f"Przycieto ExpMem {hex(exp)} -> 0x780000")
                else: notes.append(f"ExpMem OK ({hex(exp)})")
        open(os.path.join(pkg, f"{stem}.info"), "wb").write(make_icon(2, "", ()))
        open(os.path.join(sub, f"{slv_name[:-6]}.info"), "wb").write(make_icon(4, "WHDLoad", (f"SLAVE={slv_name}", "NoMMU")))
        out_lha = os.path.join(out_dir, f"{stem}_THEA1200.lha")
        write_lha_pure(out_lha, pkg)
        sha1 = hashlib.sha1(open(out_lha, "rb").read()).hexdigest()
        return out_lha, sha1, tree, notes

def run_gui():
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTextEdit, QFileDialog, QSplitter, QTreeView, QFileSystemModel, QMessageBox
    app = QApplication(sys.argv)
    class DropWin(QWidget):
        def __init__(self):
            super().__init__()
            self.setAcceptDrops(True); self.setWindowTitle("THEA1200 LHA Fixer (Linux / Windows)")
            self.resize(860, 480); self.setStyleSheet("background:#0b1120;color:#e2e8f0;font-family:Sans-Serif;")
            lay = QVBoxLayout(self)
            bar = QHBoxLayout()
            for lbl, fn in [("Wybierz plik...", self.pick_file), ("Napraw caly folder...", self.pick_dir), ("Info / Zasady v1.0.5", self.show_info)]:
                b = QPushButton(lbl); b.clicked.connect(fn); b.setStyleSheet("background:#2563eb;color:#fff;padding:6px 12px;font-weight:bold;border-radius:5px;"); bar.addWidget(b)
            lay.addLayout(bar)
            sp = QSplitter(Qt.Horizontal)
            self.fs = QFileSystemModel(); self.fs.setRootPath(""); self.fs.setNameFilters(["*.lha", "*.LHA", "*.zip", "*.ZIP"]); self.fs.setNameFilterDisables(False)
            self.tv = QTreeView(); self.tv.setModel(self.fs); self.tv.setRootIndex(self.fs.index(os.path.expanduser("~")))
            for c in (1, 2, 3): self.tv.hideColumn(c)
            self.tv.doubleClicked.connect(lambda idx: self.process_path(self.fs.filePath(idx)))
            self.log = QTextEdit(); self.log.setReadOnly(True); self.log.setStyleSheet("background:#060b19;color:#4ade80;font-family:Monospace;padding:8px;")
            self.log.setPlainText("Przeciagnij pliki .lha/.zip lub foldery tutaj (albo kliknij dwukrotnie z drzewa po lewej).\nNie wymaga pendrive'a — zapisuje gotowy plik *_THEA1200.lha obok oryginalu.")
            sp.addWidget(self.tv); sp.addWidget(self.log); sp.setSizes([320, 540]); lay.addWidget(sp, 1)
        def dragEnterEvent(self, e): e.acceptProposedAction() if e.mimeData().hasUrls() else None
        def dropEvent(self, e):
            for u in e.mimeData().urls(): self.process_path(u.toLocalFile())
        def pick_file(self):
            fp, _ = QFileDialog.getOpenFileName(self, "Wybierz .lha/.zip", os.path.expanduser("~"), "Archiwa (*.lha *.zip)")
            if fp: self.process_path(fp)
        def pick_dir(self):
            d = QFileDialog.getExistingDirectory(self, "Wybierz folder", os.path.expanduser("~"))
            if d: self.process_path(d)
        def process_path(self, p):
            if os.path.isdir(p):
                for fn in sorted(os.listdir(p)):
                    if fn.lower().endswith((".lha", ".zip")) and not fn.endswith("_THEA1200.lha"): self.process_path(os.path.join(p, fn))
                return
            try:
                out, sh, tree, nt = inspect_and_fix(p)
                self.log.append(f"\n[OK] {os.path.basename(p)} -> {out}\n  SHA-1: {sh}\n  Naprawy: {', '.join(nt)}\n  Pliki ({len(tree)}): {', '.join(tree[:8])}")
            except Exception as ex: self.log.append(f"\n[BLAD] {os.path.basename(p)}: {ex}")
        def show_info(self):
            QMessageBox.information(self, "THEA1200 v1.0.5 Info", "1. Dziala na Windows i Linux bez zewnetrznego lha.exe.\n2. Usuwa S/startup-sequence, przycina ExpMem > 7.5MB ($00780000).\n3. Tworzy ikony WBDRAWER + WBPROJECT (SLAVE=...).\n4. Limit Media Access: max 255 plikow na jeden katalog.")
    w = DropWin(); w.show(); sys.exit(app.exec())

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for arg in sys.argv[1:]:
            if os.path.isfile(arg): print(inspect_and_fix(arg)[:2])
    else: run_gui()
