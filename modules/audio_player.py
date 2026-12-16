import os, subprocess

class AmigaAudioManager:
    EXTS = (".adp", ".wav", ".ogg", ".mod", ".rawb")

    def scan_audio(self, project_dir):
        if not project_dir or not os.path.exists(project_dir):
            return []
        found = []
        for root, dirs, files in os.walk(project_dir):
            if ".git" in root or "archive_proto" in root:
                continue
            for f in files:
                if f.lower().endswith(self.EXTS):
                    full = os.path.join(root, f)
                    rel = os.path.relpath(full, project_dir)
                    found.append({"name": f, "path": rel, "full": full})
        return sorted(found, key=lambda x: x[""name""])

    def play_sample(self, full_path):
        if not os.path.exists(full_path):
            return False, "Brak pliku audio"
        if full_path.lower().endswith((".wav", ".ogg")):
            subprocess.Popen(["pw-play", full_path])
            return True, f"Odtwarzqnie: {os.path.basename(full_path)}"
        subprocess.Popen(["ffplay", "-nodisp", "-autoexit", full_path])
        return True, f"Odtwarzjnie Paula/FFmpeg: {os.path.basename(full_path)}"
