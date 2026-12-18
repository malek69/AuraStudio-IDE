import os, json
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QListWidget, QListWidgetItem, QTextEdit, QComboBox, QApplication, QMessageBox, QCheckBox
)
from PySide6.QtCore import Qt

MS_PATH = os.path.expanduser("~/.aurastudio/milestones.json")

def load_milestones_data():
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
    def __init__(self, overlay_mgr, on_sync_fn=None, parent=None):
        super().__init__(parent)
        self.overlay = overlay_mgr
        self.on_sync = on_sync_fn
        lay = QVBoxLayout(self); lay.setContentsMargins(6, 4, 6, 4); lay.setSpacing(4)
        self.setStyleSheet("background: #0b132b; border: 1px solid #1e293b; border-radius: 6px;")
        top = QHBoxLayout(); top.setSpacing(6)
        lbl = QLabel("Kamienie milowe:"); lbl.setStyleSheet("font-weight: bold; color: #38bdf8; border: none;")
        self.inp = QLineEdit(); self.inp.setPlaceholderText("Nowy cel / kamień milowy (Enter)...")
        self.inp.setStyleSheet("padding: 3px 6px; font-size: 12px;")
        self.inp.returnPressed.connect(self.add_item)
        b_add = QPushButton("+"); b_add.setFixedWidth(28); b_add.clicked.connect(self.add_item)
        b_clr = QPushButton("Wyczyść ukończone"); b_clr.clicked.connect(self.clear_done)
        top.addWidget(lbl); top.addWidget(self.inp, 1); top.addWidget(b_add); top.addWidget(b_clr)
        lay.addLayout(top)
        self.chips_lay = QHBoxLayout(); self.chips_lay.setSpacing(8)
        lay.addLayout(self.chips_lay)
        self.reload()

    def reload(self):
        while self.chips_lay.count():
            w = self.chips_lay.takeAt(0).widget()
            if w: w.deleteLater()
        data = load_milestones_data()
        if not data:
            empty = QLabel("Brak aktywnych kamieni milowych — wpisz powyżej i naciśnij Enter.")
            empty.setStyleSheet("color: #64748b; font-size: 12px; border: none;")
            self.chips_lay.addWidget(empty)
        else:
            for idx, row in enumerate(data):
                cb = QCheckBox(row["text"])
                cb.setChecked(bool(row.get("done")))
                st = "color: #64748b; text-decoration: line-through; border: none;" if row.get("done") else "color: #e2e8f0; font-weight: bold; border: none;"
                cb.setStyleSheet(st)
                cb.stateChanged.connect(lambda state, i=idx: self._toggle(i, state == Qt.Checked.value))
                self.chips_lay.addWidget(cb)
        self.chips_lay.addStretch(1)

    def _toggle(self, idx, done):
        data = load_milestones_data()
        if 0 <= idx < len(data):
            data[idx]["done"] = done
            save_milestones_data(data, self.overlay)
            self.reload()
            if callable(self.on_sync): self.on_sync()

    def add_item(self):
        t = self.inp.text().strip()
        if not t: return
        data = load_milestones_data()
        data.append({"text": t, "done": False})
        save_milestones_data(data, self.overlay)
        self.inp.clear()
        self.reload()
        if callable(self.on_sync): self.on_sync()

    def clear_done(self):
        data = [d for d in load_milestones_data() if not d.get("done")]
        save_milestones_data(data, self.overlay)
        self.reload()
        if callable(self.on_sync): self.on_sync()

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
