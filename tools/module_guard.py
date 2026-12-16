import ast, os, sys

class ModuleGuard:
    def validate_python_code(self, code_str, filename="<module>"):
        try:
            ast.parse(code_str, filename=filename)
            return True, "Skladnia Python poprawna"
        except SyntaxError as e:
            return False, f"Blad skladni {filename} linia {e.lineno}: {e.msg}"
        except Exception as e:
            return False, f"Blad walidacji: {e}"

    def safe_write_module(self, target_path, code_str):
        ok, msg = self.validate_python_code(code_str, target_path)
        if not ok:
            return False, msg
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        with open(target_path, "w", encoding="utf-8") as f:
            f.write(code_str)
        return True, f"Zapisano beziezieznie: {target_path}"
