import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QDoubleSpinBox, QMessageBox
)

class SettingsPane(QWidget):
    def __init__(self, studio_cfg, overlay_mgr, on_apply_fn, parent=None):
        super().__init__(parent)
        self.cfg = studio_cfg
        self.overlay = overlay_mgr
        self.on_apply = on_apply_fn

        lay = QVBoxLayout(self)
        lay.setSpacing(10)

        def row(lbl, w):
            r = QHBoxLayout(); l = QLabel(lbl); l.setMinimumWidth(210)
            r.addWidget(l); r.addWidget(w, 1); lay.addLayout(r)

        self.layout_box = QComboBox()
        self.layout_box.addItems(["2 Panele", "3 Panele", "Stream Twitch/YT"])
        self.layout_box.setCurrentText(self.cfg.data.get("layout_mode", "3 Panele"))
        row("Domyślny układ IDE:", self.layout_box)

        self.usb_edit = QLineEdit(self.cfg.data.get("usb_mount_base", "/run/media/malek69/EBF6-F1CB"))
        row("Ścieżka pendrive USB:", self.usb_edit)

        self.mem_spin = QDoubleSpinBox()
        self.mem_spin.setRange(2.0, 128.0); self.mem_spin.setSingleStep(0.5)
        self.mem_spin.setValue(float(self.cfg.data.get("thea1200_max_mb", 7.5)))
        row("Limit ExpMem THEA1200 (MB):", self.mem_spin)

        self.stream_url = QLineEdit(self.cfg.data.get("stream_channel", "TWITCH.TV/MALECZEK69 | YT"))
        row("Kanał Stream (Twitch / YT):", self.stream_url)

        self.stream_task = QLineEdit(self.cfg.data.get("stream_task", "Kodowanie 68k AGA & testy THEA1200"))
        row("Aktualny cel na OBS Overlay:", self.stream_task)

        obs_lbl = QLabel(f"Plik nakładki OBS Browser Source: {self.overlay.output_path}")
        obs_lbl.setStyleSheet("color: #38bdf8; font-size: 12px;")
        lay.addWidget(obs_lbl)

        btns = QHBoxLayout()
        save_btn = QPushButton("Zapisz Ustawienia & Odśwież OBS")
        save_btn.clicked.connect(self.save_all)
        btns.addWidget(save_btn)
        lay.addLayout(btns)
        lay.addStretch(1)

    def save_all(self):
        self.cfg.data["layout_mode"] = self.layout_box.currentText()
        self.cfg.data["usb_mount_base"] = self.usb_edit.text().strip()
        self.cfg.data["thea1200_max_mb"] = self.mem_spin.value()
        self.cfg.data["stream_channel"] = self.stream_url.text().strip()
        self.cfg.data["stream_task"] = self.stream_task.text().strip()
        self.cfg.save()
        if callable(self.on_apply):
            self.on_apply()
        QMessageBox.information(self, "Config", "Zapisano ustawienia i zaktualizowano nakładkę OBS!")
