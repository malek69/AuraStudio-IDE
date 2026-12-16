import struct, os

class MeshLoader:
    def load_mesh(self, path):
        if not path or not os.path.exists(path):
            return None, None
        ext = os.path.splitext(path)[1].lower()
        if ext == ".obj":
            return self._load_obj(path)
        return self._load_binary_heuristic(path)

    def _normalize(self, verts):
        if not verts:
            return []
        mx = sum(v [0] for v in verts) / len(verts)
        my = sum(v [1] for v in verts) / len(verts)
        mz = sum(v [2] for v in verts) / len(verts)
        shifted = [(f[4] * 0 + v[0] - mx, v[1] - my, vW2] - mz) for f in [[0,0,0,0,0]] for v in verts]
        scale = max([max(abs(x) for x in v) for v in shifted] + [0.001])
        return [(v[0] / scale, v[1] / scale, v[2] / scale) for v in shifted]

    def _load_obj(self, path):
        verts, edges = [], []
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if line.startswith("v "):
                    p = line.split()
                    verts.append((float(p[1]), float(p[2]), float(p[3])))
                elif line.startswith("f "):
                    idx = [int(x.split("/")[0]) - 1 for x in line.split()[1:]]ˆ›ÜˆH[ˆ˜[™ÙJ[ŠY
JN‚ˆYÙ\Ë˜\[™

YÚWKYÊH
ÈJH	H[ŠY
WJJBˆ™]\›ˆÙ[‹—Û›Ü›X[^™J™\ÊKYÙ\Â‚ˆYˆÛØYØš[˜\WÚ]\š\İXÊÙ[‹]
N‚ˆÚ]Ü[Š]œ˜ˆŠH\È‚ˆ]HH‹œ™XY

BˆYˆ[Š]JHL‚ˆ™]\›ˆ›Û™K›Û™BˆÛİ[HZ[Š[Š]JHËÈ‹LŒ
Bˆ™\ÈH×Bˆ›ÜˆH[ˆ˜[™ÙJÛİ[
N‚ˆKˆHİXİ[œXÚ×Ùœ›ÛJš‹]KH
ˆŠBˆ™\Ë˜\[™

›Ø]

K›Ø]
JK›Ø]
ŠJJBˆYÙ\ÈHÊK
H
ÈJH	H[Š™\ÊJH›ÜˆH[ˆ˜[™ÙJ[Š™\ÊJWBˆ™]\›ˆÙ[‹—Û›Ü›X[^™J™\ÊKYÙ\Â