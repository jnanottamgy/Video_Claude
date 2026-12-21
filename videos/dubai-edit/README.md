# NIGHTS LIKE THIS: a Dubai aura edit

A 38.5 s vertical reel (1080×1920, 30 fps) cut from Dubai trip footage to The Kid LAROI's
"NIGHTS LIKE THIS". It runs on the mountain-edit compositor (`../mountain-edit/tools/render.py`) with this edit's
own effects in `tools/aura.py`.

The footage, the song and every render live under `renders/`, which is gitignored. Only the code is committed.

## The story

| reel s | song | picture |
| --- | --- | --- |
| 0–1.71 | pads, then dead silence | A face in the wind, slowed right down. The picture flickers on like a tube light, a pink neon "nights like this" stutters to life, the picture strobes out and only the neon is left. |
| 1.71 | the drop | The Burj Khalifa, with DUBAI glowing in the sky *behind* the tower. |
| 1.7–5.9 | "Hold my hand… Passion" | Mirror pout, the Marina, then the desert: time slows on "passion" and AURA rises behind the main character. |
| 5.9–21.9 | verse | Night city and days in Dubai on the beat: light-flicker cuts, whips, zoom-throughs, camera-flash freezes on the poses, a triptych, location tags typing on. |
| 21.9–28.6 | pre-chorus | Golden hour slows everything down: the sun flares, the lyrics float up, then a strobe builds into… |
| 28.6 | chorus | The Burj's lasers switch on with the title: NIGHTS high up behind the spire, LIKE and THIS either side of the tower. |
| 35.4–38.5 | "It's nights like this." | Back to the face. The neon relights word by word, dies, and the picture flickers out. The loop starts on the same face. |

## Rebuild

```bash
python3 tools/music_edit.py          # renders/audio/music.wav + tools/beats.json (song 11.80-48.55 + echo)
tools/fonts.sh                       # renders/fonts
python3 tools/upscale.py S21 0.0 3.4 S21X        # 4x Real-ESRGAN for the letterboxed close-ups
python3 tools/upscale.py S00 3.8 6.0 S00B
python3 tools/upscale.py S00 6.6 8.8 S00C
python3 tools/upscale.py S14 0.0 0.95 S14X
tools/prep.sh                        # person mattes (rembg) and the tower keys (tools/keys.py)
tools/render.sh --chunk 45           # renders/picture/picture.mp4
python3 tools/mix_dubai.py           # renders/audio/mix.wav (-14 LUFS, -1.2 dBTP) + sfx_only.wav
tools/deliver.sh                     # renders/deliver/*.mp4 (H.264 High, AAC 320k, faststart)
```

`renders/src/in/IMG_Sxx.mp4` are the 28 shots cut out of the uploaded edit, with the letterboxing removed.
`tools/edl_dubai.py` is the cut list: every cut sits on the song's beat grid (`tools/beats.json`).
