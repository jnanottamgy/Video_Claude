#!/usr/bin/env bash
# Render Ajji's birthday edit with the mountain-edit compositor, vertical 1080x1920.
#   tools/render.sh [render.py args]     e.g. --stills 2.5,11.8   or   --workers 4 --chunk 40
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
TOOLS="$HERE/../mountain-edit/tools"
export EDIT_ROOT="$HERE" EDIT_SRC="$HERE/renders/src/in" OUT_W=1080 OUT_H=1920 EDL=edl_bday
export PYTHONPATH="$HERE/tools${PYTHONPATH:+:$PYTHONPATH}"
exec python3 "$TOOLS/render.py" "$@"
