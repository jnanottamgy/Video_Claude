#!/usr/bin/env bash
# The platform files for the "Why Singapore?" reel:
#   renders/sg_reel/deliver/TAXWISE_Why_Singapore_reel.mp4            picture + mix (-14 LUFS), 1080x1920 30 fps, H.264 High
#   renders/sg_reel/deliver/TAXWISE_Why_Singapore_reel_no_music.mp4   picture + effects only (add the song in the app)
#   renders/sg_reel/deliver/TAXWISE_Why_Singapore_cover.jpg           the cover (title inside the 3:4 grid crop)
set -euo pipefail
cd "$(dirname "$0")/.."
D=renders/sg_reel/deliver
mkdir -p "$D"
enc() {  # $1 audio wav, $2 output
  ffmpeg -y -v error -i renders/sg_reel/picture/picture.mp4 -i "$1" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 16 \
    -maxrate 16000k -bufsize 32000k -profile:v high -level 4.2 -g 60 -keyint_min 30 -pix_fmt yuv420p -colorspace bt709 \
    -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart "$2"
}
enc renders/sg_reel/audio/mix.wav "$D/TAXWISE_Why_Singapore_reel.mp4"
enc renders/sg_reel/audio/sfx_only.wav "$D/TAXWISE_Why_Singapore_reel_no_music.mp4"
ffmpeg -y -v error -i "$D/cover.png" -q:v 2 "$D/TAXWISE_Why_Singapore_cover.jpg"
ls -la "$D"
