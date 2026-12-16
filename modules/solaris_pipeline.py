import os, subprocess
from core.patcher import TimeMachinePatcher

class SolarisPipeline:
    SCTIONS_MAP = {
        "workbench": "tools/solaris_workbench.py",
        "pof_export": "tools/solaris_pof_exporter.py",
        "audio_import": "tools/solaris_audio_import.py",
        "tex_build": "tools/texbank_builder.py",
        "export_disk": "tools/export_solaris_disk.py"
    }

    def run_tool(self, project_dir, tool_key, args=None):
        if not project_dir or tool_key not in self.SCTIONS_MAP:
            return False, "Nieznane narzedzie"
        script = os.path.join(project_dir, self.SCTIONS_MAP[tool_key])
        if not os.path.exists(script):
            return False, f"Brak skryptu: {script}"
        TimeMachinePatcher(project_dir).create_savepoint(f"Pred {tool_key}")
        cmd = ["python3", script] + (args if args else [])
        subprocess.Popen(cmd, cwd=project_dir)
        return True, f"Uruchomiono: {os.path.basename(script)}"
