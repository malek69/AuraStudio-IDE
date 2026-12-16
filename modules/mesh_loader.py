import os, re

class MeshLoader:
    def list_asm_models(self, asm_path):
        if not asm_path or not os.path.exists(asm_path):
            return []
        with open(asm_path, "r", encoding="utf-8", errors="ignore") as f:
            return re.findall(r"^([a-zA-Z0-9_]+)_verts:", f.read(), re.M)

    def load_asm_model(self, asm_path, label):
        verts, edges = [], []
        mode = None
        with open(asm_path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                l = line.strip()
                if l == f"{label}_verts:":
                    mode = "v"
                elif l == f"{label}_mesh:":
                    mode = "m"
                elif l.startswith("dc.w") and mode == "v":
                    p = [int(x.strip()) for x in l[4:].split(",")]
                    if len(p) >= 3:
                        verts.append((p[0], p[1], p[2]))
                elif l.startswith("dc.w") and mode == "m":
                    p = l[4:].split(",")
                    if len(p) >= 3:
                        i0, i1, i2 = int(p[0]), int(p[1]), int(p[2])
                        edges.extend([(i0, i1), (i1, i2), (i2, i0)])
                elif l.endswith(":"):
                    mode = None
        return self._normalize(verts), edges

    def _normalize(self, verts):
        if not verts:
            return []
        mx = sum(v[0] for v in verts) / len(verts)
        my = sum(v[1] for v in verts) / len(verts)
        mz = sum(v[2] for v in verts) / len(verts)
        shifted = [(v[0] - mx, v[1] - my, v[2] - mz) for v in verts]
        scale = max([max(abs(x) for x in v) for v in shifted] + [0.001])
        return [(v[0] / scale, v[1] / scale, v[2] / scale) for v in shifted]
