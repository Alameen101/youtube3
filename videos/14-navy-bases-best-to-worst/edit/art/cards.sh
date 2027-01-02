#!/bin/bash
# cards.sh SVG_DIR PNG_DIR [NAMES] : draws the cards and turns them into pictures (fonts: FONTS14)
H=$(cd "$(dirname "$0")" && pwd); s=$1; p=$2; mkdir -p "$s" "$p"; python3 -B "$H/cards.py" "$s" ${3:-} || exit 1; a=(); for f in $(if [ -n "$3" ]; then for n in ${3//,/ }; do ls "$s"/${n}_*.svg; done; else ls "$s"/*.svg; fi); do a+=("$f" "$p/$(basename "${f%.svg}").png" 1760 1120); done
NODE_PATH=$(npm root -g) node "$H/shot.js" "${FONTS14:-$H/../fonts}" "${a[@]}" && ls "$p" | wc -l
