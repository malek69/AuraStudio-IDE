import os, json, re

class UniversalSceneBuilder:
    def __init__(self):
        self.scene_name = "aura3d_techdemo"
        self.objects = []

    def scan_existing_demos(self, project_dir):
        if not project_dir or not os.path.exists(project_dir):
            return []
        found = []
        for root, _, files in os.walk(project_dir):
            if ".git" in root or "archive_proto" in root:
                continue
            for f in files:
                low = f.lower()
                if ("demo" in low or "scene" in low) and low.endswith((".s", ".i", ".json")):
                    found.append(os.path.relpath(os.path.join(root, f), project_dir))
        return sorted(found)

    def import_existing_demo(self, full_path):
        self.objects.clear()
        self.scene_name = os.path.splitext(os.path.basename(full_path))[0]
        if full_path.endswith(".json"):
            data = json.load(open(full_path, "r", encoding="utf-8"))
            self.objects = data.get("objects", [])
            return len(self.objects)
        txt = open(full_path, "r", encoding="utf-8", errors="ignore").read()
        for idx, m in enumerate(re.finditer(r"dc\.w\s+(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)", txt)):
            x, y, z = int(m.group(1)), int(m.group(2)), int(m.group(3))
            self.add_block(f"Obiekt_{idx+1}", "mesh", x, y, z, 1, 2, 0)
        return len(self.objects)

    def add_block(self, label, mesh_type="cube", x=0, y=0, z=400, rot_x=1, rot_y=2, rot_z=0):
        self.objects.append({
            "label": label, "mesh": mesh_type,
            "x": int(x), "y": int(y), "z": int(z),
            "rx": int(rot_x), "ry": int(rot_y), "rz": int(rot_z)
        })
        return len(self.objects)

    def remove_block(self, index):
        if 0 <= index < len(self.objects):
            self.objects.pop(index)

    def save_scene_json(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"scene": self.scene_name, "objects": self.objects}, f, indent=2)

    def export_m68k_scene(self, out_asm_path):
        os.makedirs(os.path.dirname(out_asm_path), exist_ok=True)
        lines = [
            f"; UNIVERSAL SCENE EXPORT: {self.scene_name} (AuraStudio-IDE)",
            "        section demo_scene,data_p",
            "        even",
            f"scene_obj_count equ {len(self.objects)}",
            "scene_objects:"
        ]
        for obj in self.objects:
            lines.append(f"        ; {obj['label']} ({obj['mesh']})")
            lines.append(f"        dc.w    {obj['x']},{obj['y']},{obj['z']},{obj['rx']},{obj['ry']},{obj['rz']}")
        with open(out_asm_path, "w", encoding="utf-8") as f:
            f.write("
".join(lines) + "
")
        return True, f"Wygenerowano scene M68k ({len(self.objects)} obiektow) -> {out_asm_path}"
