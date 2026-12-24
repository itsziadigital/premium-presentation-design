#!/bin/sh
# render.sh deck.pptx outdir  -> one JPG per slide plus grid.jpg
set -e
mkdir -p "$2"
soffice --headless --convert-to pdf --outdir "$2" "$1" >/dev/null
pdftoppm -jpeg -r 90 "$2/$(basename "${1%.pptx}").pdf" "$2/s"
montage "$2"/s-*.jpg -tile 2x -geometry +8+8 -background '#888' "$2/grid.jpg"
