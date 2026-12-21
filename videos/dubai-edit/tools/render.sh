#!/usr/bin/env bash
# The Dubai edit through the mountain-edit compositor, vertical 1080x1920, into renders/picture/.
#   tools/render.sh                 the whole picture (parallel chunks)
#   tools/render.sh --stills 1.7,4.5
#   tools/render.sh --sheet 0 6 6   a contact sheet
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
TOOLS="$HERE/../mountain-edit/tools"
export EDIT_ROOT="$HERE" EDIT_SRC="$HERE/renders/src/in" OUT_W=1080 OUT_H=1920 EDL=edl_dubai
export PYTHONPATH="$HERE/tools:$TOOLS${PYTHONPATH:+:$PYTHONPATH}"
exec python3 "$TOOLS/render.py" "$@"
