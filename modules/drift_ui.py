from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QListWidget, QListWidgetItem, QLabel, QMessageBox
from PySide6.QtCore import Qt
from tools.engine_tracker import EngineDriftTracker

class DriftSyncWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.tracker = EngineDriftTracker()
        self.diffs = []
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(QLabel("Zaznacz pliki do przeniesienia z gry do silnika Aura3D:"))
        self.list_widget = QListWidget()
        lay.addWidget(self.list_widget)
        sync_btn = QPushButton("Przenies Zaznaczone do Silnika (Aura3D)")
        sync_btn.clicked.connect(self.sync_selected)
        lay.addWidget(sync_btn)

    def refresh(self, game_dir, engine_dir):
        self.list_widget.clear()
        self.diffs = self.tracker.compare_game_with_engine(game_dir, engine_dir)
        for d in self.diffs:
            item = QListWidgetItem(f"[{d['status']}] {d['rel']}")
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Unchecked)
            self.list_widget.addItem(item)

    def sync_selected(self):
        count = 0
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            if item.checkState() == Qt.Checked:
                d = self.diffs[i]
                self.tracker.push_to_engine(d["game_file"], d["engine_file"])
                count += 1
        QMessageBox.information(self, "Radar Silnika", f"Przeniesiono: {count} wybranych plikow do silnika Aura3D!")
