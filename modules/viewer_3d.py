import math, os
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QPen, QColor
from modules.mesh_loader import MeshLoader

class Viewer3DWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(340)
        self.loader = MeshLoader()
        self.ax, self.ay = 0.4, 0.6
        self.last_pos = None
        self.title_text = "Podglad 3D (Wybierz statek z listy)"
        self.verts = [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
        self.edges = [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]

    def load_asm_ship(self, asm_path, label):
        v, e = self.loader.load_asm_model(asm_path, label)
        if v and e:
            self.verts, self.edges = v, e
            self.title_text = f"{label} (V:{len(v)} | Krawedzie:{len(e)})"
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
        p.setPen(QPen(QColor("#38bdf8"), 1))
        w, h = self.width() / 2, self.height() / 2
        pts = []
        ca, sa = math.cos(self.ax), math.sin(self.ax)
        cb, sb = math.cos(self.ay), math.sin(self.ay)
        for x, y, z in self.verts:
            y1, z1 = y * ca - z * sa, y * sa + z * ca
            x2, z2 = x * cb + z1 * sb, -x * sb + z1 * cb
            f = 240 / (z2 + 4)
            pts.append((int(w + x2 * f), int(h + y1 * f)))
        for a, b in self.edges:
            if a < len(pts) and b < len(pts):
                p.drawLine(pts[a][0], pts[a][1], pts[b][0], pts[b][1])
        p.setPen(QColor("#94a3b8"))
        p.drawText(12, 22, self.title_text)
