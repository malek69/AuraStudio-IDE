import os, json
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QListWidget, QListWidgetItem, QTextEdit, QComboBox, QApplication, QMessageBox
)
from PySide6.QtCore import Qt

class StreamAndPromptPane(QWidget):
    def __init__(self, get_pdir_fn, paste_chat_fn, overlay_mgr, parent=None):
        super().__init__(parent)
        self.get_pdir, self.paste_chat, self.overlay = get_pdir_fn, paste_chat_fn, overlay_mgr
        self.ide_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.prompts_dir = os.path.join(self.ide_dir, "prompts")
        self.ms_path = os.path.expanduser("~/.aurastudio/milestones.json")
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
        if os.path.isfile(self.ms_path):
            for row in json.load(open(self.ms_path, encoding="utf-8")):
                it = QListWidgetItem(row["text"])
                it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
                it.setCheckState(Qt.Checked if row.get("done") else Qt.Unchecked)
                self.ms_list.addItem(it)

    def _save_milestones(self, *_):
        os.makedirs(os.path.dirname(self.ms_path), exist_ok=True)
        data = [{"text": self.ms_list.item(i).text(), "done": self.ms_list.item(i).checkState() == Qt.Checked} for i in range(self.ms_list.count())]
        json.dump(data, open(self.ms_path, "w", encoding="utf-8"), indent=2)
        summary = " | ".join([("[x] " if d["done"] else "[ ] ") + d["text"] for d in data[:4]]) or "Brak kamieni milowych"
        self.overlay.update_overlay("AuraStudio-IDE (Stream)", summary, "THEA1200 / AGA 68k")
