import os, re

class ShipHardpointManager:
    def read_hardpoints(self, asm_path, ship_label):
        if not asm_path or not os.path.exists(asm_path):
            return {"guns": [], "nozzles": [], "eye": (0, 0, 0), "tex_ids": []}
        txt = open(asm_path, "r", encoding="utf-8", errors="ignore").read()
        tex_ids = set()
        m_mesh = re.search(rf"^{ship_label}_mesh:\s*
\s*dc\.w\s+\d+
((?:\s*dc\.w\s+.*
)+)", txt, re.M)
        if m_mesh:
            for line in m_mesh.group(1).strip().splitlines():
                parts = line.replace("dc.w", "").strip().split(",")
                if len(parts) >= 7:
                    tex_ids.add(int(parts[6].strip()))
        return {"guns": [], "nozzles": [], "eye": (0, 0, 0), "tex_ids": sorted(tex_ids)}
