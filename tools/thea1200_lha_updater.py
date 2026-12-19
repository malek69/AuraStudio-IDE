#!/usr/bin/env python3
import os, sys, shutil
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.thea1200_lha_converter import convert_to_thea1200

def update_whdload_db(usb_root, name, sha1):
    db = os.path.join(usb_root, "THEA1200", "whdboot", "game-data", "whdload_db.xml")
    if not os.path.isfile(db): return False
    txt = open(db, "r", encoding="utf-8", errors="ignore").read()
    entry = f'\t<game filename="{name}" sha1="{sha1}">\n\t\t<name>{name}</name>\n\t\t<hardware>\nCHIPSET=AGA\nCPU=68040\nJIT=TRUE\nFAST_RAM=8\n\t\t</hardware>\n\t</game>\n'
    if sha1 in txt: return True
    if "</whdload-booter>" in txt:
        txt = txt.replace("</whdload-booter>", entry + "</whdload-booter>", 1)
        open(db, "w", encoding="utf-8").write(txt)
        return True
    return False

def batch_convert(src_dir, out_dir=None, copy_usb=True):
    usb = f"/run/media/{os.environ.get('USER', 'user')}/USB DISK"
    usb_demos = os.path.join(usb, "Demos")
    res = []
    for fn in sorted(os.listdir(src_dir)):
        if not fn.lower().endswith((".lha", ".zip")) or fn.endswith("_THEA1200.lha"): continue
        fp = os.path.join(src_dir, fn)
        try:
            out_lha, sha1, notes = convert_to_thea1200(fp, out_dir or src_dir)
            if copy_usb and os.path.isdir(usb_demos):
                shutil.copy2(out_lha, usb_demos)
                update_whdload_db(usb, os.path.basename(out_lha)[:-4], sha1)
            res.append(f"[OK] {fn} -> {os.path.basename(out_lha)} ({', '.join(notes)})")
        except Exception as e:
            res.append(f"[BLAD] {fn}: {e}")
    return res

def run_gui():
    from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTextEdit, QFileDialog, QCheckBox, QLabel
    app = QApplication(sys.argv)
    w = QWidget(); w.setWindowTitle("THEA1200 v1.0.5 — Samodzielny Updater / Konwerter LHA")
    w.resize(680, 420); w.setStyleSheet("background:#0b1120;color:#e2e8f0;font-family:Sans-Serif;")
    lay = QVBoxLayout(w)
    lay.addWidget(QLabel("Naprawia pobrane .lha/.zip pod THEA1200 v1.0.5 (ExpMem <= 7.5MB, ikony .info, brak SS1, -lh5-, SHA-1 XML):"))
    row = QHBoxLayout()
    chk_usb = QCheckBox("Kopiuj na USB DISK/Demos + aktualizuj whdload_db.xml"); chk_usb.setChecked(True)
    b_one = QPushButton("Konwertuj 1 plik..."); b_dir = QPushButton("Konwertuj caly folder...")
    for b in (b_one, b_dir): b.setStyleSheet("background:#2563eb;color:white;padding:6px 12px;font-weight:bold;border-radius:5px;")
    row.addWidget(chk_usb, 1); row.addWidget(b_one); row.addWidget(b_dir); lay.addLayout(row)
    log = QTextEdit(); log.setReadOnly(True); log.setStyleSheet("background:#060b19;color:#4ade80;font-family:Monospace;padding:8px;")
    lay.addWidget(log, 1)
    start_d = os.path.expanduser("~/Downloads") if os.path.isdir(os.path.expanduser("~/Downloads")) else os.path.expanduser("~")
    def do_one():
        fp, _ = QFileDialog.getOpenFileName(w, "Wybierz .lha / .zip", start_d, "Archiwa (*.lha *.zip)")
        if not fp: return
        try:
            out, sh, nt = convert_to_thea1200(fp)
            usb = f"/run/media/{os.environ.get('USER', 'user')}/USB DISK"
            if chk_usb.isChecked() and os.path.isdir(os.path.join(usb, "Demos")):
                shutil.copy2(out, os.path.join(usb, "Demos")); update_whdload_db(usb, os.path.basename(out)[:-4], sh)
            log.append(f"[OK] {out}\n     SHA-1: {sh} | {', '.join(nt)}")
        except Exception as ex: log.append(f"[BLAD] {ex}")
    def do_dir():
        d = QFileDialog.getExistingDirectory(w, "Wybierz folder z archiwami .lha / .zip", start_d)
        if d: log.append("\n".join(batch_convert(d, d, chk_usb.isChecked())) or "Brak plikow .lha/.zip w folderze.")
    b_one.clicked.connect(do_one); b_dir.clicked.connect(do_dir)
    w.show(); sys.exit(app.exec())

if __name__ == "__main__":
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]): print("\n".join(batch_convert(sys.argv[1])))
    else: run_gui()
