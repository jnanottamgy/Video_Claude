#!/usr/bin/env bash
# Instagram-ready files from the rendered picture and the mix:
#   renders/deliver/dubai_nights_like_this.mp4         H.264 High 1080x1920 30 fps (<=16 Mbps), AAC 48 kHz 320k, faststart
#   renders/deliver/dubai_nights_like_this_sfx_only.mp4 the same picture with only the sound effects (add the song in the app)
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
PIC="$HERE/renders/picture/picture.mp4"
OUT="$HERE/renders/deliver"
mkdir -p "$OUT"
for v in main sfx; do
  if [ "$v" = main ]; then A="$HERE/renders/audio/mix.wav"; N="dubai_nights_like_this.mp4"; else A="$HERE/renders/audio/sfx_only.wav"; N="dubai_nights_like_this_sfx_only.mp4"; fi
  ffmpeg -v error -y -i "$PIC" -i "$A" -map 0:v:0 -map 1:a:0 \
    -c:v libx264 -profile:v high -level 4.2 -preset slow -crf 18 -maxrate 16M -bufsize 32M -pix_fmt yuv420p -r 30 \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 -x264-params "keyint=60:min-keyint=30" \
    -c:a aac -b:a 320k -ar 48000 -ac 2 -shortest -movflags +faststart "$OUT/$N"
  echo "$OUT/$N"
done
