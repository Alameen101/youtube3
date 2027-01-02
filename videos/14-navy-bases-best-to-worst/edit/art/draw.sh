#!/bin/bash
# draw.sh SVG_DIR PNG_DIR PACIFIC_JSON [NAMES] : makes the drawings of draw.py (fonts: FONTS14)
H=$(cd "$(dirname "$0")" && pwd); s=$1; p=$2; mkdir -p "$s" "$p"; python3 -B "$H/draw.py" "$s" "$3" ${4:-} || exit 1; a=(); while read -r n w h; do a+=("$s/$n.svg" "$p/$n.png" "$w" "$h"); done < "$s/list.txt"; cp "$s/days.json" "$p/"
NODE_PATH=$(npm root -g) node "$H/shot.js" "${FONTS14:-$H/../fonts}" "${a[@]}" && ls "$p" | wc -l
