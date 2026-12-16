#!/bin/bash
save() {
  echo "$2" | base64 -d > "$1"
  python3 -m py_compile "$1" 2>/dev/null || true
  echo -e "\n==============================\n[OK] PLIK GOTOWY: $1\n=============================="
}
sync_gh() {
  git add . && git commit -q -m "${1:-Update}" && git push -q -u origin main && echo -e "[OK] WYSLANO NA GITHUB!\n"
}
