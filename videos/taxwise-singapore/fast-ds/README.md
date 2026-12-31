# TaxWise: "FAST-DS extended to 31 Jan 2027"

A 38 s vertical reel (1080×1920, 30 fps) with voiceover, in the US year-end reel's navy, gold and ivory.
Hook: "₹1 lakh now, or ₹10 lakh later." Then who it's for (US stocks, RSUs/ESOPs, a bank account abroad
missing from the ITR), the scheme and its new deadline (on 30 Dec 2026 the Income Tax Department moved it from
31 Dec 2026 to 31 Jan 2027: the clock strikes out DEC 31 and turns to JAN 31, 2027), the two ways in (a flat ₹1 lakh for assets already taxed
but not reported, up to ₹5 crore; 60% with immunity for undisclosed assets, up to ₹1 crore), the Black Money
Act fallout (120% tax and penalty, a ₹10 lakh penalty, prosecution), and "Comment FAST".

Figures from secondary tax-advisory sources (Finance Act 2026 Chapter IV, FAST-DS Rules 2026, the Black
Money Act 2015). Check them against the official CBDT text before posting.

## Rebuild

```bash
# voice: Kokoro af_heart, local and free (needs: pip install kokoro-onnx soundfile)
for f in audio/lines/*.txt; do npx --yes hyperframes@0.10.82 tts --text-file $f --voice af_heart --speed 1.08 -o ${f%.txt}.wav; done
python3 tools/vo_build.py      # audio/vo.wav + vo_timing.json (line spans, Whisper word times)
python3 tools/timing.py        # timing.js: every scene event and caption anchored to a spoken word (and the page's length)
npx --yes hyperframes@0.8.191 render -o renders/fast_ds_picture.mp4
python3 tools/mix_fast.py      # audio/mix.wav: voice + ticking-clock bed + effects, -14 LUFS / -1.2 dBTP
ffmpeg -i renders/fast_ds_picture.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 -profile:v high -crf 18 \
  -maxrate 16M -bufsize 32M -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart renders/deliver/taxwise_fast_ds_extended.mp4
```

The script is in `vo_lines.json`: what is spoken (`tts`, also in `audio/lines/*.txt`) and what the captions show
(`text`). Audio and renders stay out of git.
