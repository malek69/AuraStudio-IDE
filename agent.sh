#!/bin/bash
save() {
  echo "$2" | base64 -d > "$1" && echo "Zapisano: $1"
}
sync_gh() {
  git add . && git commit -m "${1:-Update from mobile}" && git push -u origin main
}
