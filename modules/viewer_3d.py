import math, os
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QPen, QColor
from modules.mesh_loader import MeshLoader

class Viewer3DWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(340)
        self.loader = MeshLoader()
        self.ax = 0.4
        self.ay = 0.6
        self.last_pos = None
        self.title_text = "Bryla Domyslna (Obracaj myszka)"
        self.verts = [(-1,-1,-1), (1,-1,-1), (1,1,-1), (-1,1,-1),
                      (-1,-1,1), (1,-1,1), (1,1,1), (-1,1,1)]
        self.edges = [(0,1), (1,2), (2,3), (3,0),
                      (4,5), (5,6), (6,7), (7,4),
                      (0,4), (1,5), (2,6), (3,7)]

    def load_from_file(self, path):
        v, e = self.loader.load_mesh(path)
        if v and e:
            self.verts, self.edges = v, e
            self.title_text = f"{os.path.basename(path)} (V:{len(v)} E:{len(e)})"
            self.update()

    def mousePressEvent(self, e):
        self.last_pos = e.position()

    def mouseMoveEvent(self, e):
        if self.last_pos:
            d = e.position() - self.last_pos
            self.ay += d.x() * 0.01
            self.ax += d.y() * 0.01
            self.last_pos = e.position()
            self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#091721"))
        p.setPen(QPen(QColor("#38bdf8"), 2))
        w, h = self.width() / 2, self.height() / 2
        pts = []
        for x, y, z in self.verts:
            y1 = y * math.cos(self.ax) - z * math.sin(self.ax)
            z1 = y * math.sin(self.ax) + z * math.cos(self.ax)
            x2 = x * math.cos(self.ay) + z1 * math.sin(self.ay)
            z2 = -1 * x * math.sin(self.ay) + z1 * math.cos(self.ay)
            f = 240 / (z2 + 4)
            pts.append((int(w + x2 * f), int(h + y1 * f)))
        for a, b in self.edges:
            if a < len(pts) and b < len(pts):
                p.drawLine(pts[a][0], pts[a][1], pts[b][0], pts[b][1])
        p.setPen(QColor("#94a3b8"))
        p.drawText(12, 22, self.title_text)
