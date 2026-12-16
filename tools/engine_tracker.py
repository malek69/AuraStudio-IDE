import os, hashlib, shutil

class EngineDriftTracker:
    def __hash(self, path):
        if not os.path.isfile(path):
            return None
        with open(path, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()[:8]

    def compare_game_with_engine(self, game_dir, engine_dir):
        if not game_dir or not engine_dir:
            return []
        diffs = []
        for sub in ["engine", "audio", "sound", "tools"]:
            g_sub, e_sub = os.path.join(game_dir, sub), os.path.join(engine_dir, sub)
            if not os.path.isdir(g_sub) or not os.path.isdir(e_sub):
                continue
            for root, _, filenames in os.walk(g_sub):
                for f in sorted(filenames):
                    if not f.endswith((".i", ".s", ".py")):
                        continue
                    gf = os.path.join(root, f)
                    rel_sub = os.path.relpath(gf, g_sub)
                    ef = os.path.join(e_sub, rel_sub)
                    gh, eh = self.__hash(gf), self.__hash(ef)
                    if gh != eh:
                        status = "NOWY W GRZE" if eh is None else ("KONFLIKT (Nowszy w silniku)" if os.path.getmtime(ef) > os.path.getmtime(gf) else "ZMIENIONY W GRZE")
                        diffs.append({"rel": os.path.join(sub, rel_sub), "status": status, "game_file": gf, "engine_file": ef})
        return diffs

    def push_to_engine(self, game_file, engine_file):
        if not os.path.isfile(game_file):
            return False, f"Brak pliku źródłowego: {game_file}"
        os.makedirs(os.path.dirname(engine_file), exist_ok=True)
        shutil.copy2(game_file, engine_file)
        return True, f"Zsynchronizowano {os.path.basename(game_file)} do repozytorium silnika!"
