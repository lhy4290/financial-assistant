#!/bin/sh
# 用 headless Chrome 把 build/f-*.html 拍成 build/out/<id>.png
# 用法（Git Bash）：sh tools/screenshots/render.sh
# 可用環境變數 CHROME 指定瀏覽器路徑
D="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)/build"
CH="${CHROME:-/c/Program Files/Google/Chrome/Application/chrome.exe}"
mkdir -p "$D/out"
for f in "$D"/f-*.html; do
  id=$(basename "$f" .html); id=${id#f-}
  "$CH" --headless=new --disable-gpu --hide-scrollbars --window-size=520,960 \
    --virtual-time-budget=6000 --allow-file-access-from-files \
    --screenshot="$D/out/$id.png" "file:///$f" 2>/dev/null
  echo "rendered $id"
done
