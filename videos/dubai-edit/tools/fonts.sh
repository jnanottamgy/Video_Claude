#!/usr/bin/env bash
# Fonts for the Dubai edit as TTF for PIL (SIL Open Font License), from the @fontsource npm packages, plus the
# footage engine's own set (Anton, Instrument Serif, Inter, JetBrains Mono) copied from mountain-edit if present.
#   tools/fonts.sh  ->  renders/fonts/*.ttf
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p renders/fonts
cp -n ../mountain-edit/renders/fonts/*.ttf renders/fonts/ 2>/dev/null || true
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
(cd "$T" && for p in great-vibes playfair-display anton instrument-serif inter jetbrains-mono; do npm pack --silent "@fontsource/$p" > /dev/null; done \
  && for t in *.tgz; do mkdir -p "${t%.tgz}" && tar xzf "$t" -C "${t%.tgz}"; done)
python3 - "$T" <<'PY'
import glob, os, sys
from fontTools.ttLib import TTFont
for w in ["great-vibes-latin-400-normal", "playfair-display-latin-400-italic", "playfair-display-latin-600-italic",
          "anton-latin-400-normal", "instrument-serif-latin-400-italic", "instrument-serif-latin-400-normal",
          "inter-latin-600-normal", "inter-latin-800-normal", "inter-latin-300-normal", "jetbrains-mono-latin-400-normal",
          "jetbrains-mono-latin-700-normal"]:
    out = os.path.join("renders/fonts", w + ".ttf")
    if os.path.exists(out):
        continue
    src = glob.glob(os.path.join(sys.argv[1], "*", "package", "files", w + ".woff2"))[0]
    t = TTFont(src); t.flavor = None; t.save(out); print(w)
PY
ls renders/fonts
