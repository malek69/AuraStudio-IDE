import os, json
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QListWidget, QListWidgetItem, QTextEdit, QComboBox, QApplication, QMessageBox, QCheckBox
)
from PySide6.QtCore import Qt

from core.milestones import load_ms, toggle_ms, add_ms

def load_milestones_data(pdir=None):
    return load_ms(pdir)[1]
def _old_load():
    if os.path.isfile(MS_PATH):
        try:
            return json.load(open(MS_PATH, encoding="utf-8"))
        except Exception:
            return []
    return []

def save_milestones_data(data, overlay=None):
    os.makedirs(os.path.dirname(MS_PATH), exist_ok=True)
    with open(MS_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    if overlay:
        summary = " | ".join([("[x] " if d["done"] else "[ ] ") + d["text"] for d in data[:4]]) or "Brak kamieni milowych"
        overlay.update_overlay("AuraStudio-IDE (Stream)", summary, "THEA1200 / AGA 68k")

class MilestoneRibbon(QWidget):
    def __init__(self, get_pdir_fn, overlay_mgr=None, on_sync_fn=None, paste_chat_fn=None, parent=None):
        super().__init__(parent)
        self.get_pdir, self.overlay, self.on_sync, self.paste_chat, self._fp, self._show_done = get_pdir_fn, overlay_mgr, on_sync_fn, paste_chat_fn, None, False
        from PySide6.QtWidgets import QProgressBar
        lay = QVBoxLayout(self); lay.setSpacing(5); lay.setContentsMargins(6, 6, 6, 6)
        hdr = QHBoxLayout(); hdr.setSpacing(4)
        self.lbl = QLabel("ROADMAP"); self.lbl.setStyleSheet("font-weight:bold;color:#38bdf8;font-size:12px;")
        self.b_tog = QPushButton("Zaliczone (0) ▸"); self.b_tog.setCheckable(True); self.b_tog.setStyleSheet("font-size:10px;padding:2px 6px;background:#0f172a;color:#94a3b8;border:1px solid #1e293b;border-radius:4px;")
        self.b_tog.clicked.connect(self._toggle_done)
        hdr.addWidget(self.lbl); hdr.addStretch(1); hdr.addWidget(self.b_tog); lay.addLayout(hdr)
        self.pbar = QProgressBar(); self.pbar.setFixedHeight(18); self.pbar.setAlignment(Qt.AlignCenter)
        self.pbar.setStyleSheet("QProgressBar{background:#0f172a;color:#fff;font-weight:bold;font-size:10px;border:1px solid #334155;border-radius:4px;}QProgressBar::chunk{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #0284c7,stop:1 #22d3ee);}")
        lay.addWidget(self.pbar)
        top = QHBoxLayout(); top.setSpacing(4)
        self.inp = QLineEdit(); self.inp.setPlaceholderText("Nowy cel (Enter)..."); self.inp.returnPressed.connect(self.add_item)
        b_add = QPushButton("+"); b_add.setFixedWidth(26); b_add.clicked.connect(self.add_item)
        top.addWidget(self.inp, 1); top.addWidget(b_add); lay.addLayout(top)
        self.lst = QListWidget(); self.lst.setWordWrap(True); self.lst.setResizeMode(QListWidget.Adjust); self.lst.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff); self.lst.setSpacing(3)
        self.lst.setStyleSheet("QListWidget{background:#060b19;border:1px solid #1e293b;border-radius:6px;padding:4px;font-size:11px;color:#e2e8f0;}QListWidget::item{padding:4px 5px;border-radius:4px;}QListWidget::item:selected{background:#1e3a8a;color:#fff;}")
        self.lst.itemChanged.connect(self._on_chk); lay.addWidget(self.lst, 1)
        act = QHBoxLayout(); act.setSpacing(4)
        b_ai = QPushButton("⚡ Cel do AI"); b_ai.setStyleSheet("background:#0369a1;color:#fff;font-weight:bold;font-size:11px;padding:3px 7px;border-radius:4px;"); b_ai.clicked.connect(self.send_goal_ai)
        b_del = QPushButton("🗑"); b_del.setFixedWidth(26); b_del.clicked.connect(self.del_item)
        b_git = QPushButton("🔄"); b_git.setFixedWidth(26); b_git.clicked.connect(self._sync_git)
        act.addWidget(b_ai, 1); act.addWidget(b_del); act.addWidget(b_git); lay.addLayout(act)
    def _toggle_done(self): self._show_done = self.b_tog.isChecked(); self.reload()
    def reload(self):
        from PySide6.QtGui import QColor
        self.lst.blockSignals(True); self.lst.clear()
        fp, rows = load_ms(self.get_pdir()); self._fp = fp
        done = sum(1 for r in rows if r["done"]); tot = len(rows); pct = int((done / tot) * 100) if tot else 0
        self.lbl.setText(os.path.basename(fp) if fp else "ROADMAP"); self.b_tog.setText(f"Zaliczone ({done}) {chr(9662) if self._show_done else chr(9656)}")
        self.pbar.setFormat(f"{pct}% ({done}/{tot})"); self.pbar.setValue(pct)
        by_line = {r["line"]: r for r in rows}; first_todo = True
        if fp and os.path.isfile(fp):
            for idx, raw in enumerate(open(fp, encoding="utf-8", errors="ignore")):
                s = raw.strip()
                if s.startswith("## "):
                    h = QListWidgetItem("▸ " + s[3:].replace("*", "")); h.setFlags(Qt.NoItemFlags); h.setForeground(QColor("#38bdf8")); h.setBackground(QColor("#0f2942"))
                    f = h.font(); f.setBold(True); h.setFont(f); self.lst.addItem(h)
                elif idx in by_line:
                    r = by_line[idx]
                    if r["done"] and not self._show_done: continue
                    clean = r["text"].replace("**", "")
                    if not r["done"] and first_todo:
                        clean = "▶ " + clean; first_todo = False
                    it = QListWidgetItem(clean); it.setData(Qt.UserRole, idx)
                    it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsUserCheckable)
                    it.setCheckState(Qt.Checked if r["done"] else Qt.Unchecked)
                    if r["done"]: it.setForeground(QColor("#64748b")); f = it.font(); f.setStrikeOut(True); it.setFont(f)
                    elif clean.startswith("▶ "): it.setBackground(QColor("#0c2440")); it.setForeground(QColor("#f8fafc")); f = it.font(); f.setBold(True); it.setFont(f)
                    self.lst.addItem(it)
        self.lst.blockSignals(False)
    def _on_chk(self, it):
        if it.data(Qt.UserRole) is not None: toggle_ms(self._fp, it.data(Qt.UserRole), it.checkState() == Qt.Checked); self.reload()
        if callable(self.on_sync): self.on_sync()
    def add_item(self):
        t = self.inp.text().strip()
        if t: add_ms(self.get_pdir(), t); self.inp.clear(); self.reload()
        if callable(self.on_sync): self.on_sync()
    def del_item(self):
        it = self.lst.currentItem()
        if not it or it.data(Qt.UserRole) is None or not self._fp: return
        lines = open(self._fp, encoding="utf-8").readlines(); del lines[it.data(Qt.UserRole)]
        open(self._fp, "w", encoding="utf-8").writelines(lines); self.reload()
    def send_goal_ai(self):
        it = self.lst.currentItem()
        txt = (it.text().lstrip("▶ ") if it and it.data(Qt.UserRole) is not None else "")
        if not txt:
            _, rows = load_ms(self.get_pdir()); todo = [r["text"].replace("**", "") for r in rows if not r["done"]]
            txt = todo[0] if todo else ""
        if txt:
            msg = f"Realizujemy cel z ROADMAP: {txt}"
            QApplication.clipboard().setText(msg)
            if callable(self.paste_chat): self.paste_chat(msg)
    def _sync_git(self):
        from modules.github_docs import GitHubDocsManager
        if self.get_pdir(): _, msg = GitHubDocsManager().sync_readme_roadmap(self.get_pdir(), os.path.basename(self.get_pdir())); QMessageBox.information(self, "GitHub Sync", msg)
class StreamAndPromptPane(QWidget):
    def __init__(self, get_pdir_fn, paste_chat_fn, overlay_mgr, on_sync_fn=None, parent=None):
        super().__init__(parent)
        self.get_pdir, self.paste_chat, self.overlay, self.on_sync = get_pdir_fn, paste_chat_fn, overlay_mgr, on_sync_fn
        self.ide_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.prompts_dir = os.path.join(self.ide_dir, "prompts")
        self._mode = "MODUL"
        lay = QVBoxLayout(self); lay.setSpacing(5); lay.setContentsMargins(4, 4, 4, 4)
        top = QHBoxLayout(); top.addWidget(QLabel("Projekt:"))
        self.file_box = QComboBox(); self.file_box.currentTextChanged.connect(self._load_selected_file); top.addWidget(self.file_box, 1)
        b_save = QPushButton("Zapisz"); b_save.clicked.connect(self._save_selected_file); top.addWidget(b_save)
        self.b_send = QPushButton("⚡ Wyślij Sterowanie AI"); self.b_send.setStyleSheet("background:#1d4ed8;color:white;font-weight:bold;padding:4px 10px;border-radius:4px;")
        self.b_send.clicked.connect(self.send_prompt_to_chat); top.addWidget(self.b_send); lay.addLayout(top)
        mr = QHBoxLayout(); mr.setSpacing(4); mr.addWidget(QLabel("Tryb AI:"))
        self.m_btns = {}
        for mid, mlbl in [("MODUL","🛠 Nowy Moduł"), ("FIX","🐞 Diagnoza & Fix"), ("WIKI","📚 Audyt & Wiki")]:
            b = QPushButton(mlbl); b.setCheckable(True); b.setChecked(mid=="MODUL")
            b.setStyleSheet("QPushButton{padding:3px 7px;font-size:11px;background:#0f172a;color:#94a3b8;border:1px solid #1e293b;border-radius:4px;} QPushButton:checked{background:#0369a1;color:white;border:1px solid #38bdf8;font-weight:bold;}")
            b.clicked.connect(lambda _, x=mid: self._set_mode(x)); self.m_btns[mid] = b; mr.addWidget(b)
        mr.addStretch(1); lay.addLayout(mr)
        self.editor = QTextEdit(); self.editor.setStyleSheet("background:#060b19;color:#e2e8f0;border:1px solid #1e293b;font-family:Monospace;font-size:12px;")
        self.editor.textChanged.connect(self._upd_btn); lay.addWidget(self.editor, 1)
        self.refresh_files()
    def _set_mode(self, mid):
        self._mode = mid
        for k, b in self.m_btns.items(): b.setChecked(k == mid)
        self._upd_btn()
    def _upd_btn(self):
        sz = len(self.build_combined_prompt().encode("utf-8"))
        self.b_send.setText(f"⚡ Wyślij Sterowanie AI ({sz} B)")
    def refresh_files(self):
        if not os.path.isdir(self.prompts_dir): return
        cur = self.file_box.currentText(); self.file_box.blockSignals(True); self.file_box.clear()
        for f in sorted(os.listdir(self.prompts_dir)):
            if f.endswith(".md"): self.file_box.addItem(f)
        self.file_box.blockSignals(False)
        if cur: self.select_project_prompt(cur)
        elif self.file_box.count(): self._load_selected_file(self.file_box.currentText())
    def select_project_prompt(self, name):
        for i in range(self.file_box.count()):
            if name.lower() in self.file_box.itemText(i).lower():
                self.file_box.setCurrentIndex(i); self._load_selected_file(self.file_box.itemText(i)); break
    def _load_selected_file(self, fn):
        fp = os.path.join(self.prompts_dir, fn)
        if fn and os.path.isfile(fp): self.editor.setPlainText(open(fp, encoding="utf-8", errors="ignore").read()); self._upd_btn()
    def _save_selected_file(self):
        fn = self.file_box.currentText()
        if fn: open(os.path.join(self.prompts_dir, fn), "w", encoding="utf-8").write(self.editor.toPlainText()); self._upd_btn()
    def build_combined_prompt(self):
        fn = self.file_box.currentText(); parts = []
        for gf in ("00_GLOWNE_WYTYCZNE.md", "WHDLOAD_I_EMULATORY_WYTYCZNE.md"):
            gp = os.path.join(self.prompts_dir, gf)
            if os.path.isfile(gp) and fn != gf: parts.append(open(gp, encoding="utf-8").read().strip())
        cur = self.editor.toPlainText().strip()
        if cur: parts.append(cur)
        modes = {"MODUL":"TRYB AI: Tworz male, czyste moduly .i/.py (<1.2 KB) z kontrola CRC32 i code_cop.py.","FIX":"TRYB AI: Zero zgadywania - najpierw twardy dowod z whdload.i/inspekcji HUNK, potem atomowa poprawka.","WIKI":"TRYB AI: Uruchom code_cop.py, odswiez docs/wiki/ i zweryfikuj spojnosc engine/."}
        parts.append(modes.get(self._mode, ""))
        _, rows = load_ms(self.get_pdir() if callable(self.get_pdir) else "")
        todo = [r["text"] for r in rows if not r["done"]][:2]
        if todo: parts.append("## AKTYWNY CEL Z ROADMAPY:\n- " + "\n- ".join(todo))
        return "\n\n---\n\n".join(parts) + "\n"
    def copy_full_prompt(self): QApplication.clipboard().setText(self.build_combined_prompt())
    def send_prompt_to_chat(self):
        txt = self.build_combined_prompt(); QApplication.clipboard().setText(txt)
        if callable(self.paste_chat): self.paste_chat(txt)

    def _load_milestones(self): self._upd_btn()

    def select_for_project(self, name): self.select_project_prompt(name)
