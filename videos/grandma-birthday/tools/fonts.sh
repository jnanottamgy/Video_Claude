#!/usr/bin/env bash
# Playful fonts as TTF for PIL (SIL Open Font License), from the @fontsource npm packages:
# Fredoka 700 (round, friendly words), Luckiest Guy 400 (comic pops), Pacifico 400 (the script "dear").
#   tools/fonts.sh  ->  renders/fonts/*.ttf
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p renders/fonts
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
(cd "$T" && for p in fredoka luckiest-guy pacifico; do npm pack --silent "@fontsource/$p" > /dev/null; done \
  && for t in *.tgz; do mkdir -p "${t%.tgz}" && tar xzf "$t" -C "${t%.tgz}"; done)
python3 - "$T" <<'PY'
import glob, os, sys
from fontTools.ttLib import TTFont
for w in ["fredoka-latin-700-normal", "fredoka-latin-500-normal", "luckiest-guy-latin-400-normal", "pacifico-latin-400-normal"]:
    src = glob.glob(os.path.join(sys.argv[1], "*", "package", "files", w + ".woff2"))[0]
    t = TTFont(src)
    t.flavor = None
    t.save(os.path.join("renders/fonts", w + ".ttf"))
    print(w)
PY
