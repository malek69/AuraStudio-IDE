import os, py_compile
for root, _, files in os.walk("."):
    for f in files:
        if f.endswith(".py"):
            py_compile.compile(os.path.join(root, f), doraise=True)
from tools.project_registry import ProjectRegistry
from modules.drift_ui import DriftSyncWidget
from modules.demo_director_ui import DemoDirectorWidget
reg = ProjectRegistry()
assert "AuraStudio-IDE (Self-Dev)" in reg.get_active_projects(), "Brak profilu IDE!"
print("[OK] 100% plikow .py skompilowanych bez bledow! Aktywne projekty:", reg.get_active_projects())
