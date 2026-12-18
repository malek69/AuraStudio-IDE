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
    def __init__(self, get_pdir_fn, overlay_mgr, on_sync_fn=None, parent=None):
        super().__init__(parent)
        self.get_pdir, self.overlay, self.on_sync, self._fp, self._show_done = get_pdir_fn, overlay_mgr, on_sync_fn, None, False
        lay = QVBoxLayout(self); lay.setContentsMargins(6, 6, 6, 6); lay.setSpacing(6)
        hdr = QHBoxLayout(); hdr.setSpacing(4)
        self.lbl = QLabel("ROADMAP"); self.lbl.setStyleSheet("font-weight:bold;color:#38bdf8;font-size:12px;")
        self.b_tog = QPushButton("Zaliczone (0) ▸"); self.b_tog.setCheckable(True); self.b_tog.setStyleSheet("padding:2px 6px;font-size:11px;")
        self.b_tog.clicked.connect(self._toggle_done)
        b_git = QPushButton("Git ↑"); b_git.setStyleSheet("padding:2px 8px;font-size:11px;min-width:48px;"); b_git.setToolTip("Sync README & ROADMAP na GitHub"); b_git.clicked.connect(self._sync_git)
        hdr.addWidget(self.lbl, 1); hdr.addWidget(self.b_tog); hdr.addWidget(b_git); lay.addLayout(hdr)
        from PySide6.QtWidgets import QProgressBar
        self.pbar = QProgressBar(); self.pbar.setFixedHeight(20); self.pbar.setAlignment(Qt.AlignCenter)
        self.pbar.setStyleSheet("QProgressBar{background:#0f172a;color:#ffffff;font-weight:bold;font-size:11px;border:1px solid #334155;border-radius:5px;}QProgressBar::chunk{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #0284c7,stop:1 #22d3ee);border-radius:4px;}")
        lay.addWidget(self.pbar)
        top = QHBoxLayout(); top.setSpacing(4)
        self.inp = QLineEdit(); self.inp.setPlaceholderText("Nowy cel (Enter)..."); self.inp.returnPressed.connect(self.add_item)
        b_add = QPushButton("+"); b_add.setFixedWidth(28); b_add.clicked.connect(self.add_item)
        top.addWidget(self.inp, 1); top.addWidget(b_add); lay.addLayout(top)
        self.lst = QListWidget(); self.lst.setWordWrap(True); self.lst.setResizeMode(QListWidget.Adjust); self.lst.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff); self.lst.setSpacing(3)
        self.lst.setStyleSheet("QListWidget{background:#060b19;border:1px solid #1e293b;border-radius:6px;padding:4px;font-size:12px;color:#e2e8f0;}QListWidget::item{padding:3px 4px;border-radius:4px;}")
        self.lst.itemChanged.connect(self._on_chk); lay.addWidget(self.lst, 1)
    def _toggle_done(self):
        self._show_done = self.b_tog.isChecked()
        self.reload()

    def reload(self):
        from PySide6.QtGui import QColor
        self.lst.blockSignals(True); self.lst.clear()
        fp, rows = load_ms(self.get_pdir()); self._fp = fp
        done = sum(1 for r in rows if r["done"]); tot = len(rows); pct = int((done / tot) * 100) if tot else 0
        self.lbl.setText(os.path.basename(fp) if fp else "ROADMAP")
        self.b_tog.setText(f"Zaliczone ({done}) {'▾' if self._show_done else '▸'}")
        self.pbar.setFormat(f"{pct}%  ({done}/{tot} ukończono)"); self.pbar.setValue(pct)
        by_line = {r["line"]: r for r in rows}
        if fp and os.path.isfile(fp):
            for idx, raw in enumerate(open(fp, encoding="utf-8", errors="ignore")):
                s = raw.strip()
                if s.startswith("## "):
                    h = QListWidgetItem(s[3:]); h.setFlags(Qt.NoItemFlags); h.setForeground(QColor("#38bdf8"))
                    f = h.font(); f.setBold(True); h.setFont(f); self.lst.addItem(h)
                elif idx in by_line:
                    r = by_line[idx]
                    if r["done"] and not self._show_done: continue
                    it = QListWidgetItem(r["text"]); it.setData(Qt.UserRole, idx)
                    it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsUserCheckable)
                    it.setCheckState(Qt.Checked if r["done"] else Qt.Unchecked)
                    if r["done"]:
                        it.setForeground(QColor("#64748b")); f = it.font(); f.setStrikeOut(True); it.setFont(f)
                    self.lst.addItem(it)
        self.lst.blockSignals(False)

    def _on_chk(self, it):
        if it.data(Qt.UserRole) is None: return
        toggle_ms(self._fp, it.data(Qt.UserRole), it.checkState() == Qt.Checked); self.reload()
        if callable(self.on_sync): self.on_sync()

    def add_item(self):
        t = self.inp.text().strip()
        if t: add_ms(self.get_pdir(), t); self.inp.clear(); self.reload()
        if callable(self.on_sync): self.on_sync()

    def _sync_git(self):
        from modules.github_docs import GitHubDocsManager
        pdir = self.get_pdir()
        if pdir:
            from PySide6.QtWidgets import QMessageBox
            _, msg = GitHubDocsManager().sync_readme_roadmap(pdir, os.path.basename(pdir))
            QMessageBox.information(self, "GitHub Sync", msg)

class StreamAndPromptPane(QWidget):
    def __init__(self, get_pdir_fn, paste_chat_fn, overlay_mgr, on_sync_fn=None, parent=None):
        super().__init__(parent)
        self.get_pdir, self.paste_chat, self.overlay = get_pdir_fn, paste_chat_fn, overlay_mgr
        self.on_sync = on_sync_fn
        self.ide_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.prompts_dir = os.path.join(self.ide_dir, "prompts")
        self.anon_enabled = False

        lay = QVBoxLayout(self); lay.setSpacing(6); lay.setContentsMargins(4, 4, 4, 4)

        top = QHBoxLayout()
        top.addWidget(QLabel("Plik promptu:"))
        self.file_box = QComboBox()
        self.file_box.currentTextChanged.connect(self._load_selected_file)
        top.addWidget(self.file_box, 1)
        b_save = QPushButton("Zapisz Plik"); b_save.clicked.connect(self._save_selected_file)
        b_copy = QPushButton("Kopiuj (Wytyczne+Projekt)"); b_copy.clicked.connect(self.copy_full_prompt)
        b_send = QPushButton("Wklej do Nowej Rozmowy"); b_send.clicked.connect(self.send_prompt_to_chat)
        top.addWidget(b_save); top.addWidget(b_copy); top.addWidget(b_send)
        lay.addLayout(top)

        self.editor = QTextEdit()
        self.editor.setStyleSheet("background: #060b19; color: #e2e8f0; border: 1px solid #1e293b; font-family: Monospace; font-size: 13px;")
        lay.addWidget(self.editor, 2)

        m_row = QHBoxLayout()
        self.ms_input = QLineEdit(); self.ms_input.setPlaceholderText("Kamień milowy na stream (Enter = dodaj)...")
        self.ms_input.returnPressed.connect(self.add_milestone)
        b_add = QPushButton("Dodaj"); b_add.clicked.connect(self.add_milestone)
        b_del = QPushButton("Usuń"); b_del.clicked.connect(self.del_milestone)
        m_row.addWidget(QLabel("Kamienie milowe:")); m_row.addWidget(self.ms_input, 1); m_row.addWidget(b_add); m_row.addWidget(b_del)
        lay.addLayout(m_row)

        self.ms_list = QListWidget()
        self.ms_list.setMaximumHeight(110)
        self.ms_list.itemChanged.connect(self._save_milestones)
        lay.addWidget(self.ms_list, 1)

        self.refresh_files()
        self._load_milestones()

    def refresh_files(self):
        os.makedirs(self.prompts_dir, exist_ok=True)
        cur = self.file_box.currentText()
        self.file_box.blockSignals(True)
        self.file_box.clear()
        files = sorted(f for f in os.listdir(self.prompts_dir) if f.endswith((".md", ".txt")))
        self.file_box.addItems(files)
        if cur in files: self.file_box.setCurrentText(cur)
        elif len(files) > 1: self.file_box.setCurrentIndex(1)
        self.file_box.blockSignals(False)
        self._load_selected_file(self.file_box.currentText())

    def select_for_project(self, proj_name):
        key = proj_name.lower().split()[0]
        for i in range(self.file_box.count()):
            if key in self.file_box.itemText(i).lower():
                self.file_box.setCurrentIndex(i)
                break

    def _load_selected_file(self, fn):
        if not fn: return
        fp = os.path.join(self.prompts_dir, fn)
        if os.path.isfile(fp):
            self.editor.setPlainText(open(fp, "r", encoding="utf-8", errors="ignore").read())

    def _save_selected_file(self):
        fn = self.file_box.currentText()
        if not fn: return
        with open(os.path.join(self.prompts_dir, fn), "w", encoding="utf-8") as f:
            f.write(self.editor.toPlainText())
        QMessageBox.information(self, "Prompty", f"Zapisano: prompts/{fn}")

    def build_combined_prompt(self):
        fn = self.file_box.currentText()
        g_path = os.path.join(self.prompts_dir, "00_GLOWNE_WYTYCZNE.md")
        base = open(g_path, "r", encoding="utf-8").read().strip() if os.path.isfile(g_path) else ""
        cur = self.editor.toPlainText().strip()
        if fn == "00_GLOWNE_WYTYCZNE.md" or not base:
            return cur
        return f"{base}\n\n---\n\n{cur}\n"

    def copy_full_prompt(self):
        QApplication.clipboard().setText(self.build_combined_prompt())

    def send_prompt_to_chat(self):
        txt = self.build_combined_prompt()
        QApplication.clipboard().setText(txt)
        if callable(self.paste_chat):
            self.paste_chat(txt)

    def add_milestone(self):
        t = self.ms_input.text().strip()
        if not t: return
        it = QListWidgetItem(t)
        it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
        it.setCheckState(Qt.Unchecked)
        self.ms_list.addItem(it)
        self.ms_input.clear()
        self._save_milestones()

    def del_milestone(self):
        for it in self.ms_list.selectedItems():
            self.ms_list.takeItem(self.ms_list.row(it))
        self._save_milestones()

    def _load_milestones(self):
        self.ms_list.blockSignals(True)
        self.ms_list.clear()
        for row in load_milestones_data():
            it = QListWidgetItem(row["text"])
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(Qt.Checked if row.get("done") else Qt.Unchecked)
            self.ms_list.addItem(it)
        self.ms_list.blockSignals(False)

    def _save_milestones(self, *_):
        data = [{"text": self.ms_list.item(i).text(), "done": self.ms_list.item(i).checkState() == Qt.Checked} for i in range(self.ms_list.count())]
        save_milestones_data(data, self.overlay)
        if callable(self.on_sync): self.on_sync()
