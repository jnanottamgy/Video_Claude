#!/usr/bin/env bash
# Ajji's birthday deliverables: the picture (renders/picture/picture.mp4) muxed with the mix (renders/audio/mix.wav).
#   tools/deliver.sh  ->  renders/deliver/Ajji_Birthday.mp4   1080x1920, H.264 High CRF 17, AAC 320 kb/s, faststart
#                         renders/deliver/Ajji_Birthday_cover.jpg   a frame from the finale
set -euo pipefail
cd "$(dirname "$0")/.."
D=renders/deliver
mkdir -p "$D"
ffmpeg -y -v error -i renders/picture/picture.mp4 -i renders/audio/mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow \
  -crf 17 -maxrate 14000k -bufsize 28000k -profile:v high -level 4.2 -g 60 -pix_fmt yuv420p -colorspace bt709 \
  -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart "$D/Ajji_Birthday.mp4"
ffmpeg -y -v error -ss 25.6 -i renders/picture/picture.mp4 -frames:v 1 -q:v 2 "$D/Ajji_Birthday_cover.jpg"
ls -la "$D"
