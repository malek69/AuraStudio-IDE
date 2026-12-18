import json, os, py_compile
for root, _, files in os.walk("."):
    if ".git" in root: continue
    for f in files:
        if f.endswith(".py"):
            py_compile.compile(os.path.join(root, f), doraise=True)
for fn in os.listdir("profiles"):
    if fn.endswith(".json"):
        data = json.load(open(os.path.join("profiles", fn), encoding="utf-8"))
        assert "theme" in data and "build_cmd" in data, f"Niepelny profil: {fn}"
from tools.project_registry import ProjectRegistry
from core.milestones import load_ms
from modules.drift_ui import DriftSyncWidget
from modules.demo_director_ui import DemoDirectorWidget
reg = ProjectRegistry()
assert "AuraStudio-IDE (Self-Dev)" in reg.get_active_projects(), "Brak profilu IDE!"
assert os.path.isfile("prompts/00_GLOWNE_WYTYCZNE.md"), "Brak 00_GLOWNE_WYTYCZNE.md!"
load_ms(".")
print("[OK] 100% plikow .py, profili JSON i modulow zweryfikowane! Projekty:", reg.get_active_projects())
