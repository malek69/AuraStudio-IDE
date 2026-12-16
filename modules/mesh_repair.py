import os, shutil

class MeshRepairTool:
    def backup_model(self, mesh_path):
        if not os.path.exists(mesh_path):
            return None
        backup_dir = os.path.expanduser("~/.aurastudio/mesh_backups")
        os.makedirs(backup_dir, exist_ok=True)
        dst = os.path.join(backup_dir, os.path.basename(mesh_path))
        shutil.copy2(mesh_path, dst)
        return dst

    def inspect_header(self, mesh_path):
        if not os.path.exists(mesh_path):
            return {"ok": False, "msg": "Brak pliku"}
        size = os.path.getsize(mesh_path)
        with open(mesh_path, "rb") as f:
            head = f.read(16)
        magic = head[:4].decode("ascii", errors="ignore")
        return {"ok": True, "size": size, "magic": magic, "hex": head.hex()}
