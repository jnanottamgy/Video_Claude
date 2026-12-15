"""The reel's music: a 40.0 s edit of the supplied instrumental, plus the beat map every scene is cut to.

The track is 116.70 BPM (beat 0.51412 s, measured over 160 beats). Its drop lands at 8.335 s, after one beat of
silence. The edit:
  reel  0.000-36.503  <- song  4.222-40.725   intro bars -2/-1 (with the silence), then 15 3/4 bars of the beat
  reel 36.503-37.000  silence: the last beat of the phrase is muted, the song's own stop gesture
  reel 37.000-40.000  <- song  8.335-...     the drop's hit again (808 + chord), ringing out under the logo

    python3 why-singapore/tools/music_edit.py   ->  renders/sg_reel/audio/music.wav, why-singapore/beats.json
"""
import json, os
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))            # why-singapore/
PROJ = os.path.dirname(HERE)                                                   # videos/taxwise-singapore/
SR = 48000
BEAT = 0.51412
DROP_SONG = 8.335
START_SONG = DROP_SONG - 8 * BEAT          # 4.222: two bars before the drop
STOP = 71 * BEAT                           # 36.503: the muted last beat of the second phrase
FINAL = 37.000                             # the final hit (frame 1110), 17 ms ahead of the grid
END = 40.000

def main():
    y, sr = sf.read(os.path.join(PROJ, "renders/sg_reel/analysis/song.wav"), always_2d=True)
    assert sr == SR
    out = np.zeros((int(END * SR), 2))
    a0, n = int(round(START_SONG * SR)), int(round(STOP * SR))
    seg = y[a0:a0 + n].copy()
    seg[:240] *= np.linspace(0, 1, 240)[:, None]                  # 5 ms in
    seg[-480:] *= np.linspace(1, 0, 480)[:, None] ** 2              # 10 ms out into the stop
    out[:n] = seg
    # the final hit: the drop's 808 and chord, stopped before its snare (1.03 s in), then a dark hall tail.
    # The low band (the 808) fades over 1.5 s; everything above it is gone by 1.0 s; the tail rings to the end.
    from scipy.signal import butter, sosfiltfilt
    h0, hn = int(round(DROP_SONG * SR)), int(round(1.55 * SR))
    hit = y[h0:h0 + hn].copy()
    t = np.arange(hn) / SR
    lp = butter(4, 120, "low", fs=SR, output="sos")
    low = sosfiltfilt(lp, hit, axis=0); rest = hit - low
    def fade(a, b):
        u = np.clip((t - a) / (b - a), 0, 1); return (0.5 + 0.5 * np.cos(np.pi * u))[:, None]
    dry = low * fade(0.55, 1.50) + rest * fade(0.42, 0.98)
    rng = np.random.default_rng(7)
    L = int(3.0 * SR); tt = np.arange(L) / SR
    ir = rng.standard_normal((L, 2)) * np.exp(-tt / 0.75)[:, None]
    ir = sosfiltfilt(butter(2, 3800, "low", fs=SR, output="sos"), ir, axis=0)
    ir[:int(0.018 * SR)] = 0
    src = sosfiltfilt(butter(2, 160, "high", fs=SR, output="sos"), rest * fade(0.42, 0.98), axis=0)
    wet = np.stack([fftconvolve(src[:, c], ir[:, c]) for c in range(2)], 1)
    wet *= 0.55 * np.sqrt((src[: int(0.4 * SR)] ** 2).mean()) / (np.sqrt((wet[: int(0.6 * SR)] ** 2).mean()) + 1e-12)
    f0 = int(round(FINAL * SR))
    tail = np.zeros((len(out) - f0, 2))
    tail[: min(hn, len(tail))] += dry[: len(tail)]
    m = min(len(wet), len(tail)); tail[:m] += wet[:m]
    out[f0:] += tail
    out[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))[:, None]
    os.makedirs(os.path.join(PROJ, "renders/sg_reel/audio"), exist_ok=True)
    sf.write(os.path.join(PROJ, "renders/sg_reel/audio/music.wav"), out.astype(np.float32), SR, subtype="FLOAT")

    beats = [round(k * BEAT, 4) for k in range(72)] + [FINAL]
    bars = [round(k * 4 * BEAT, 4) for k in range(18)] + [FINAL]
    snares = [round(DROP_SONG - START_SONG + (2 + 4 * k) * BEAT, 4) for k in range(16)]
    json.dump(dict(fps=30, duration=END, frames=int(END * 30), bpm=round(60 / BEAT, 3), beat=BEAT,
                   drop=round(8 * BEAT, 4), stop=round(STOP, 4), final_hit=FINAL,
                   beats=beats, bars=bars, snares=snares,
                   note="reel seconds. bars = downbeats (the 808); snares = beat 3 of each bar after the drop; "
                        "the intro (0-4.113) has no drums and goes silent at 3.599; scene cuts are at round(30*t)"),
              open(os.path.join(HERE, "beats.json"), "w"), indent=1)
    print("music.wav", out.shape[0] / SR, "s; drop", 8 * BEAT, "stop", STOP, "final", FINAL)

if __name__ == "__main__":
    main()
