import base64
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QMainWindow, QDockWidget, QDialog, QVBoxLayout, QHBoxLayout,
                               QCheckBox, QPushButton, QComboBox, QInputDialog)

class DockWorkspaceManager:
    def __init__(self, win, cfg):
        self.win, self.cfg, self.docks = win, cfg, {}
        self.win.setDockOptions(QMainWindow.AllowNestedDocks | QMainWindow.AllowTabbedDocks | QMainWindow.AnimatedDocks)
        self._save_tmr = QTimer(self.win); self._save_tmr.setSingleShot(True); self._save_tmr.setInterval(600)
        self._save_tmr.timeout.connect(lambda: self.save_preset("_auto"))

    def register(self, key, title, widget, area=Qt.RightDockWidgetArea):
        d = QDockWidget(title, self.win); d.setObjectName(f"dock_{key}"); d.setWidget(widget)
        d.setFeatures(QDockWidget.DockWidgetMovable | QDockWidget.DockWidgetFloatable | QDockWidget.DockWidgetClosable)
        d.visibilityChanged.connect(lambda _: self._save_tmr.start())
        d.dockLocationChanged.connect(lambda _: self._save_tmr.start())
        self.win.addDockWidget(area, d); self.docks[key] = d; return d

    def save_preset(self, name="default"):
        self.cfg.data.setdefault("dock_presets", {})[name] = base64.b64encode(bytes(self.win.saveState())).decode("ascii")
        self.cfg.save()

    def load_preset(self, name="default"):
        raw = self.cfg.data.get("dock_presets", {}).get(name)
        if raw:
            self.win.restoreState(base64.b64decode(raw))
            self.save_preset("_auto")
            return True
        return False

    def open_configurator(self):
        dlg = QDialog(self.win); dlg.setWindowTitle("Konfigurator Okien & Układu"); dlg.resize(480, 420); lay = QVBoxLayout(dlg)
        for d in self.docks.values():
            r = QHBoxLayout(); cb = QCheckBox(d.windowTitle()); cb.setChecked(d.isVisible()); cb.toggled.connect(d.setVisible)
            bf = QPushButton("Odepnij / Dokuj"); bf.clicked.connect(lambda _, x=d: x.setFloating(not x.isFloating()))
            r.addWidget(cb, 1); r.addWidget(bf); lay.addLayout(r)
        presets = self.cfg.data.setdefault("dock_presets", {"default": ""})
        keys = [k for k in dict.fromkeys(presets.keys()) if k != "_auto"] or ["default"]
        pr = QHBoxLayout(); box = QComboBox(); box.addItems(keys)
        b_ld = QPushButton("Wczytaj"); b_ld.clicked.connect(lambda: self.load_preset(box.currentText()))
        b_ov = QPushButton("Nadpisz"); b_ov.clicked.connect(lambda: self.save_preset(box.currentText()))
        b_nw = QPushButton("Nowy..."); b_nw.clicked.connect(lambda: self._save_as(box))
        b_dl = QPushButton("Usuń"); b_dl.clicked.connect(lambda: self._del_preset(box))
        pr.addWidget(box, 1); pr.addWidget(b_ld); pr.addWidget(b_ov); pr.addWidget(b_nw); pr.addWidget(b_dl)
        lay.addLayout(pr); dlg.exec()

    def _save_as(self, box):
        nm, ok = QInputDialog.getText(self.win, "Zapisz układ", "Nazwa nowego układu:", text=box.currentText())
        if ok and nm.strip() and nm.strip() != "_auto":
            n = nm.strip(); self.save_preset(n)
            if box.findText(n) < 0: box.addItem(n)
            box.setCurrentText(n)

    def _del_preset(self, box):
        n = box.currentText()
        if n in ("default", "_auto") or box.count() <= 1: return
        self.cfg.data.get("dock_presets", {}).pop(n, None); self.cfg.save()
        box.removeItem(box.currentIndex())
