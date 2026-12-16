import glob, os
from modules.mesh_repair import MeshRepairTool
files = sorted(glob.glob(os.path.expanduser("~/astral-frontier-aga/**/*.msh"), recursive=True))
print(f"Znaleziono .msh: {len(files)}")
for f in files[:5]:
    print(os.path.basename(f), MeshRepairTool().inspect_header(f))
