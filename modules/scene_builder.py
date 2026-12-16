import os, json

class UniversalSceneBuilder:
    def __init__(self):
        self.scene_name = "aura3d_techdemo"
        self.objects = []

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
