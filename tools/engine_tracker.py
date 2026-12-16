import os, hashlib, shutil

class EngineDriftTracker:
    def __hash(self, path):
        if not os.path.exists(path):
            return None
        with open(path, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()[:8]

    def compare_game_with_engine(self, game_dir, engine_dir):
        if not game_dir or not engine_dir:
            return []
        diffs = []
        for sub in ["engine", "audio", "sound", "tools"]:
            g_sub = os.path.join(game_dir, sub)
            e_sub = os.path.join(engine_dir, sub)
            if not os.path.isdir(g_sub) or not os.path.isdir(e_sub):
                continue
            for f in sorted(os.listdir(g_sub)):
                gf = os.path.join(g_sub, f)
                ef = os.path.join(e_sub, f)
                if os.path.isfile(gf) and f.endswith((".i", ".s", ".py")):
                    gh, eh = self.__hash(gf), self.__hash(ef)
                    if gh != eh:
                        status = "NOWY W GRZE" if eh is None else "ZMIENIONY W GRZE"
                        diffs.append({"rel": f"{sub}/{f}", "status": status, "game_file": gf, "engine_file": ef})
        return diffs

    def push_to_engine(self, game_file, engine_file):
        os.makedirs(os.path.dirname(engine_file), exist_ok=True)
        shutil.copy2(game_file, engine_file)
        return True, f"Zsynchronizovano {os.path.basename(game_file)} do repozytorium silnika!"
