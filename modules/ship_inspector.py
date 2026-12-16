import os, re
from core.patcher import TimeMachinePatcher

class ShipInspector:
    def analyze_asm(self, asm_path):
        if not asm_path or not os.path.exists(asm_path):
            return []
        txt = open(asm_path, "r", encoding="utf-8", errors="ignore").read()
        ships = re.findall(r"^([a-zA-Z0-9_]+)_verts:", txt, re.M)
        report = []
        for s in ships:
            m_verts = re.search(rf"^{s}_vert_count\s+equ\s+(\d+)", txt, re.M)
            m_tris = re.search(rf"^{s}_mesh:\s*
\s*dc\.w\s+(\d+)", txt, re.M)
            vc = int(m_verts.group(1)) if m_verts else 0
            tc = int(m_tris.group(1)) if m_tris else 0
            status = "OK (50 FPS)" if tc <= 450 else "CIEZKI (Optymalizuj pod THEA1200)"
            report.append({"name": s, "verts": vc, "tris": tc, "status": status})
        return report
