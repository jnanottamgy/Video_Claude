#!/usr/bin/env bash
# Rebuild the US year-end reel (38.6 s, 1080x1920, 30 fps) for TaxWise Consultants. See PLAN.md.
# Inputs (kept OUT of git: the repo is public):
#   renders/src/us_reel/ric_flair_drip_instrumental.mp3   the client's music
#   library/sfx/**/*.wav                                  the SFX library (restore: python3 library/tools/sfx.py check)
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p renders/us_reel/analysis renders/us_reel/audio
ffmpeg -y -v error -i renders/src/us_reel/ric_flair_drip_instrumental.mp3 -ar 48000 -c:a pcm_s24le renders/us_reel/analysis/song.wav
python3 us-tax/tools/music_map.py
python3 us-tax/tools/music_edit.py
for s in us_open us_moves us_brand us_end; do
  (cd "slots/$s" && rm -rf renders/png && npx --yes hyperframes@0.8.191 render . --format png-sequence -q high -o ./renders/png)
done
NODE_PATH=$(npm root -g) node why-singapore/tools/overlay_assets.js     # the watermark (shared with the Singapore reel)
NODE_PATH=$(npm root -g) node us-tax/tools/cover.js
for i in 0 1 2 3; do python3 us-tax/tools/composite.py --part "$i/4" & done; wait
python3 us-tax/tools/composite.py --join 4
python3 us-tax/tools/mix.py
us-tax/deliver.sh
