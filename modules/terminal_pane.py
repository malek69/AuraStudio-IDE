import os
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPlainTextEdit, QLineEdit, QPushButton, QApplication, QLabel
from PySide6.QtCore import QProcess
from PySide6.QtGui import QFont, QTextCursor

class InteractiveConsolePane(QWidget):
    def __init__(self, get_cwd_fn, send_to_chat_fn=None, parent=None):
        super().__init__(parent)
        self.get_cwd = get_cwd_fn
        self.send_to_chat = send_to_chat_fn
        self.cwd = self._resolve_cwd()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        bar = QHBoxLayout()
        self.cwd_lbl = QLabel(f"Katalog: {self.cwd}")
        bar.addWidget(self.cwd_lbl, 1)
        for t, sl in [("Wklej & Wykonaj", self.paste_and_run), ("Kopiuj wynik", self.copy_output), ("Wklej do Czatu", self.push_output_to_chat), ("Ctrl+C", self.send_sigint), ("Wyczyść", self.clear_output)]:
            b = QPushButton(t); b.clicked.connect(sl); bar.addWidget(b)
        lay.addLayout(bar)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Monospace", 10))
        self.output.setStyleSheet("background: #060b19; color: #e2e8f0; border: 1px solid #1e293b; padding: 6px;")
        lay.addWidget(self.output, 1)
        ib = QHBoxLayout()
        self.cmd_input = QLineEdit()
        self.cmd_input.setFont(QFont("Monospace", 10))
        self.cmd_input.setPlaceholderText("Wpisz lub wklej komendę bash (Enter = wykonaj)...")
        self.cmd_input.returnPressed.connect(self.run_input_line)
        b1 = QPushButton("Wklej"); b1.clicked.connect(self.paste_to_input)
        b2 = QPushButton("Wykonaj"); b2.clicked.connect(self.run_input_line)
        ib.addWidget(self.cmd_input, 1); ib.addWidget(b1); ib.addWidget(b2)
        lay.addLayout(ib)
        self.proc = QProcess(self)
        self.proc.setProcessChannelMode(QProcess.MergedChannels)
        self.proc.readyReadStandardOutput.connect(self._on_stdout)
        self.proc.finished.connect(self._on_finished)
        self._start_shell()

    def _resolve_cwd(self):
        d = self.get_cwd() if callable(self.get_cwd) else self.get_cwd
        return d if (d and os.path.isdir(d)) else os.path.expanduser("~")

    def _start_shell(self):
        self.cwd = self._resolve_cwd()
        self.cwd_lbl.setText(f"Katalog: {self.cwd}")
        self.proc.setWorkingDirectory(self.cwd)
        self.proc.start("/bin/bash", ["-i"])

    def set_project_dir(self, new_dir):
        if new_dir and os.path.isdir(new_dir) and new_dir != self.cwd:
            self.cwd = new_dir; self.cwd_lbl.setText(f"Katalog: {new_dir}"); self.send_command(f'cd "{new_dir}" && pwd')

    def _append_text(self, txt):
        self.output.moveCursor(QTextCursor.End); self.output.insertPlainText(txt); self.output.moveCursor(QTextCursor.End)

    def _on_stdout(self):
        d = bytes(self.proc.readAllStandardOutput()).decode("utf-8", errors="replace")
        if d: self._append_text(d)

    def _on_finished(self):
        self._append_text("\n[Powłoka zakończona - restart...]\n"); self._start_shell()

    def send_command(self, cmd):
        cmd = (cmd or "").strip("\r\n")
        if not cmd: return
        if self.proc.state() != QProcess.Running: self._start_shell()
        self._append_text(f"\n$ {cmd}\n"); self.proc.write((cmd + "\n").encode("utf-8"))

    def run_input_line(self):
        c = self.cmd_input.text(); self.cmd_input.clear(); self.send_command(c)

    def paste_to_input(self):
        t = QApplication.clipboard().text() or ""
        if "\n" in t.strip(): self.send_command(t)
        else: self.cmd_input.setText(self.cmd_input.text() + t.strip()); self.cmd_input.setFocus()

    def paste_and_run(self):
        t = QApplication.clipboard().text() or ""
        if t.strip(): self.send_command(t)

    def copy_output(self):
        cur = self.output.textCursor()
        t = cur.selectedText().replace("\u2029", "\n") if cur.hasSelection() else "\n".join(self.output.toPlainText().splitlines()[-40:])
        QApplication.clipboard().setText(t)

    def push_output_to_chat(self):
        self.copy_output()
        if callable(self.send_to_chat): self.send_to_chat(QApplication.clipboard().text())

    def send_sigint(self):
        if self.proc.state() == QProcess.Running: self.proc.write(bytes([3]))

    def clear_output(self): self.output.clear()

    def cleanup(self):
        if self.proc.state() == QProcess.Running: self.proc.terminate(); self.proc.waitForFinished(500)
