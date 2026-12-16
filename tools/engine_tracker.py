import os, hashlib, shutil

class EngineDriftTracker:
    def _hash(self, path):
        if not os.path.exists(path):
            return None
        return hashlib.md5(open(path, "rb").read()).hexdigest()[:8]

    def compare_game_with_engine(self, game_dir, engine_dir):
        if not game_dir or not engine_dir:
            return []
        g_eng = os.path.join(game_dir, "engine")
        e_eng = os.path.join(engine_dir, "engine")
        if not os.path.isdir(g_eng) or not os.path.isdir(e_eng):
            return []
        diffs = []
        for f in sorted(os.listdir(g_eng)):
            gf = os.path.join(g_eng, f)
            ef = os.path.join(e_eng, f)
            if os.path.isfile(gf):
                gh, eh = self._hash(gf), self._hash(ef)
                if gh != eh:
                    status = "NOWY PLIK W GRZE" if eh is None else "ZMIENIONY W GRZE"
                    diffs.append({"file": f, "status": status, "game_file": gf, "engine_file": ef})
        return diffs

    def push_to_engine(self, game_file, engine_file):
        os.makedirs(os.path.dirname(engine_file), exist_ok=True)
        shutil.copy2(game_file, engine_file)
        return True, f"Przeniesiono {os.path.basename(game_file)} do glownego silnika!"
