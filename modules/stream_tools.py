import os, json
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QListWidget, QListWidgetItem, QFileDialog, QApplication
)
from PySide6.QtCore import Qt

def anonymize_text(txt):
    home = os.path.expanduser("~")
    user = os.path.basename(home)
    return (txt or "").replace(home, "~").replace(user, "dev")

class StreamAndPromptPane(QWidget):
    def __init__(self, get_pdir_fn, paste_chat_fn, overlay_mgr, parent=None):
        super().__init__(parent)
        self.get_pdir, self.paste_chat, self.overlay = get_pdir_fn, paste_chat_fn, overlay_mgr
        self.ms_path = os.path.expanduser("~/.aurastudio/milestones.json")
        self.prompt_path = os.path.expanduser("~/.aurastudio/last_prompt.txt")
        self.anon_enabled = False

        lay = QVBoxLayout(self); lay.setSpacing(6); lay.setContentsMargins(4, 4, 4, 4)

        p_row = QHBoxLayout()
        self.prompt_lbl = QLabel("Prompt nowej rozmowy: (brak pliku)")
        b_load = QPushButton("Wczytaj Prompt (.txt/.md)")
        b_send = QPushButton("Wklej do Nowej Rozmowy")
        b_load.clicked.connect(self.load_prompt_file)
        b_send.clicked.connect(self.send_prompt_to_chat)
        p_row.addWidget(self.prompt_lbl, 1); p_row.addWidget(b_load); p_row.addWidget(b_send)
        lay.addLayout(p_row)

        m_row = QHBoxLayout()
        self.ms_input = QLineEdit(); self.ms_input.setPlaceholderText("Nowy kamień milowy na stream (Enter = dodaj)...")
        self.ms_input.returnPressed.connect(self.add_milestone)
        b_add = QPushButton("Dodaj"); b_add.clicked.connect(self.add_milestone)
        b_del = QPushButton("Usuń"); b_del.clicked.connect(self.del_milestone)
        m_row.addWidget(QLabel("Kamienie milowe:")); m_row.addWidget(self.ms_input, 1); m_row.addWidget(b_add); m_row.addWidget(b_del)
        lay.addLayout(m_row)

        self.ms_list = QListWidget()
        self.ms_list.itemChanged.connect(self._save_milestones)
        lay.addWidget(self.ms_list, 1)
        self._load_milestones()
        if os.path.isfile(self.prompt_path):
            self.prompt_lbl.setText(f"Prompt gotowy ({os.path.getsize(self.prompt_path)} B)")

    def load_prompt_file(self):
        pdir = self.get_pdir() or os.path.expanduser("~")
        path, _ = QFileDialog.getOpenFileName(self, "Wybierz plik z promptem dla nowej rozmowy", pdir, "Text/Markdown (*.txt *.md);;All (*)")
        if path:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                txt = f.read()
            os.makedirs(os.path.dirname(self.prompt_path), exist_ok=True)
            with open(self.prompt_path, "w", encoding="utf-8") as f:
                f.write(txt)
            self.prompt_lbl.setText(f"Prompt: {os.path.basename(path)} ({len(txt)} zn.)")

    def send_prompt_to_chat(self):
        if os.path.isfile(self.prompt_path):
            with open(self.prompt_path, "r", encoding="utf-8") as f:
                txt = f.read()
            if self.anon_enabled:
                txt = anonymize_text(txt)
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
