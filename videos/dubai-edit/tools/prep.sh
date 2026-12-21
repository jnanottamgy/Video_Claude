#!/usr/bin/env bash
# Mattes for the edit: people (rembg u2net_human_seg via mountain-edit's prep.py) and the luma keys (tools/keys.py).
#   tools/prep.sh D4 V5 ...    (default: every shot with a matte)
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
TOOLS="$HERE/../mountain-edit/tools"
export EDIT_ROOT="$HERE" EDIT_SRC="$HERE/renders/src/in" OUT_W=1080 OUT_H=1920 EDL=edl_dubai
export PYTHONPATH="$HERE/tools:$TOOLS${PYTHONPATH:+:$PYTHONPATH}"
if [ $# -eq 0 ]; then
  set -- $(python3 -c "import edl_dubai as e; print(' '.join(s['id'] for s in e.SHOTS if s.get('matte') == 'human'))")
  python3 "$HERE/tools/keys.py"
fi
exec python3 "$TOOLS/prep.py" "$@"
