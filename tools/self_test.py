import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from tools.project_registry import ProjectRegistry
from modules.studio_3d import Studio3DManager
from modules.audio_player import AmigaAudioManager
from modules.mod_importer import ModImporter
p = ProjectRegistry().find_local_path("Astral Frontier: Solaris")
m = Studio3DManager().scan_models(p)
a = AmigaAudioManager().scan_audio(p)
t = ModImporter().find_existing_tools(p)
print(f"[OK] Solaris: folder={bool(p)}, modele3D={len(m)}, audio={len(a)}, tools={len(t)}")
