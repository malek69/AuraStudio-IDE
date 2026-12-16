import ast
import os

class ModuleGuard:
    def validate_python_code(self, code_str, filename="<module>"):
        try:
            ast.parse(code_str, filename=filename)
            return True, "Składnia Python poprawna"
        except SyntaxError as e:
            return False, f"Błąd składni {filename} linia {e.lineno}: {e.msg}"
        except Exception as e:
            return False, f"Błąd walidacji: {e}"

    def safe_write_module(self, target_path, code_str):
        if target_path.endswith(".py"):
            ok, msg = self.validate_python_code(code_str, target_path)
            if not ok:
                return False, msg
        os.makedirs(os.path.dirname(os.path.abspath(target_path)), exist_ok=True)
        tmp_path = f"{target_path}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write(code_str)
        os.replace(tmp_path, target_path)
        return True, f"Zapisano bezpiecznie: {target_path}"
