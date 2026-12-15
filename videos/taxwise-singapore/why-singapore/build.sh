#!/usr/bin/env bash
# Rebuild the "Why Singapore?" reel (40.0 s, 1080x1920, 30 fps) for TaxWise Consultants. See PLAN.md.
#
# Inputs (kept OUT of git: the repo is public):
#   renders/src/sg_reel/superhero_instrumental.mp3   the client's music (Metro Boomin, "Superhero" instrumental)
#   library/sfx/**/*.wav                             the SFX library (restore: python3 library/tools/sfx.py check)
# Tools: ffmpeg, python3 (numpy scipy opencv soundfile pyloudnorm librosa), node + npx (HyperFrames 0.8.191, Playwright).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p renders/sg_reel/analysis renders/sg_reel/audio

# 1. the music: decode, map, cut the 40 s edit and the beat map (why-singapore/beats.json)
ffmpeg -y -v error -i renders/src/sg_reel/superhero_instrumental.mp3 -ar 48000 -c:a pcm_s24le renders/sg_reel/analysis/song.wav
python3 why-singapore/tools/music_map.py
python3 why-singapore/tools/music_edit.py

# 2. the scenes: one HyperFrames project each (why-singapore/BRIEF.md, SPEC_*.md)
for s in why_hook why_reveal why_tax why_zero why_start why_global why_aaa why_taxwise why_end; do
  (cd "slots/$s" && rm -rf renders/png && npx --yes hyperframes@0.8.191 render . --format png-sequence -q high -o ./renders/png)
done

# 3. overlay assets and the cover (Playwright, brand fonts)
NODE_PATH=$(npm root -g) node why-singapore/tools/overlay_assets.js
NODE_PATH=$(npm root -g) node why-singapore/tools/cover.js

# 4. the picture: 4 parallel parts, then joined
for i in 0 1 2 3; do python3 why-singapore/tools/composite.py --part "$i/4" & done; wait
python3 why-singapore/tools/composite.py --join 4

# 5. the sound, then the platform files
python3 why-singapore/tools/mix.py
why-singapore/deliver.sh
