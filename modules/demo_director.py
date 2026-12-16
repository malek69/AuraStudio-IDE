import os, re
from core.patcher import TimeMachinePatcher

class DemoDirector:
    def scan_demo_files(self, project_dir):
        if not project_dir or not os.path.exists(project_dir):
            return []
        found = []
        for root, _, files in os.walk(project_dir):
            if ".git" in root or "archive_proto" in root:
                continue
            for f in files:
                low = f.lower()
                if low.endswith((".i", ".s")) and ("scene" in low or "demo" in low):
                    found.append(os.path.relpath(os.path.join(root, f), project_dir))
        return sorted(found)

    def parse_acts(self, full_path):
        if not full_path or not os.path.exists(full_path):
            return []
        txt = open(full_path, "r", encoding="utf-8", errors="ignore").read()
        acts = []
        blocks = re.split(r"(?=^[a-zA-Z0-9_]+:\s*$)", txt, flags=re.M)
        for b in blocks:
            m_lbl = re.match(r"^([a-zA-Z0-9_]+):", b.strip())
            if not m_lbl:
                continue
            lbl = m_lbl.group(1)
            m_oz = re.search(r"move\.w\s+#(-?\d+)\s*,\s*cam_oz", b)
            m_mesh = re.search(r"lea\s+([a-zA-Z0-9_]+)(?:\(pc\))?\s*,\s*a0", b)
            acts.append({
                "label": lbl,
                "cam_oz": int(m_oz.group(1)) if m_oz else -150,
                "mesh": m_mesh.group(1) if m_mesh else "brak",
                "stars": "draw_256_starfield" in b,
                "zbuf": "clear_zbuffer" in b
            })
        return acts

    def append_new_act(self, project_dir, rel_path, act_name, mesh_label="torus_verts", cam_oz=-180, use_stars=True):
        full = os.path.join(project_dir, rel_path)
        if not os.path.exists(full):
            return False, "Brak pliku sceny"
        TimeMachinePatcher(project_dir).create_savepoint(f"Nowy akt dema: {act_name}")
        star_line = "    jsr     draw_256_starfield\n" if use_stars else ""
        block = (
            f"\n{act_name}:\n"
            f"    jsr     clear_chunky\n"
            f"    jsr     clear_zbuffer_v2\n"
            f"{star_line}"
            f"    clr.w   cam_ox\n"
            f"    clr.w   cam_oy\n"
            f"    move.w  #{int(cam_oz)},cam_oz\n"
            f"    move.w  #0,cam_sin\n"
            f"    move.w  #256,cam_cos\n"
            f"    move.w  d7,d0\n"
            f"    move.w  d7,d1\n"
            f"    move.w  d7,d2\n"
            f"    jsr     build_rot_matrix_3d\n"
            f"    lea     {mesh_label}(pc),a0\n"
            f"    lea     v2_proj_buf,a1\n"
            f"    jsr     transform_and_project_verts\n"
            f"    rts\n"
        )
        with open(full, "a", encoding="utf-8") as f:
            f.write(block)
        return True, f"Dodano klocek aktu {act_name} do {rel_path}"
