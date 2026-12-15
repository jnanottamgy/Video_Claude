"""The US year-end reel's music: 38.6 s of the supplied "Ric Flair Drip" instrumental (re-prod), cut on its own form.

The track is exactly 100 BPM (beat 0.600 s, bar 2.400 s; grid phase 0.076 s). It breaks down at 57.7 s, goes silent for
two beats at 66.08, drops at 67.28; breaks down again at 86.48, silent 94.88-96.06, drops at 96.08.
  reel  0.0-36.0  <- song 62.476-98.476   the breakdown's second half, the silence, the drop (reel 4.8), 8 bars of beat,
                                           the breakdown (reel 24.0), the silence (32.4), the drop (33.6), one bar
  reel 36.0-38.6  <- song 98.476-...       that downbeat's 808 and chord, stopped before its clap, ringing out in a dark hall

    python3 us-tax/tools/music_edit.py   ->  renders/us_reel/audio/music.wav, us-tax/beats.json
"""
import json, os
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfiltfilt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # us-tax/
PROJ = os.path.dirname(HERE)
SR, BEAT, PH = 48000, 0.600, 0.076
S0 = PH + 26 * 4 * BEAT                    # 62.476: bar 26 of the song
CUT = 36.0                                 # reel time of the last downbeat (song 98.476)
END = 38.6


def main():
    y, sr = sf.read(os.path.join(PROJ, "renders/us_reel/analysis/song.wav"), always_2d=True)
    assert sr == SR
    out = np.zeros((int(END * SR), 2))
    a0, n = int(round(S0 * SR)), int(round(CUT * SR))
    seg = y[a0:a0 + n].copy()
    seg[:240] *= np.linspace(0, 1, 240)[:, None]
    seg[-240:] *= np.linspace(1, 0, 240)[:, None]
    out[:n] = seg
    # the ring-out: the downbeat at song 98.476, its clap (+0.6 s) cut, the 808 left to bloom, a dark hall behind
    h0, hn = int(round((S0 + CUT) * SR)), int(round(1.4 * SR))
    hit = y[h0:h0 + hn].copy()
    t = np.arange(hn) / SR
    low = sosfiltfilt(butter(4, 120, "low", fs=SR, output="sos"), hit, axis=0); rest = hit - low
    def fade(a, b):
        u = np.clip((t - a) / (b - a), 0, 1); return (0.5 + 0.5 * np.cos(np.pi * u))[:, None]
    dry = low * fade(0.40, 1.35) + rest * fade(0.30, 0.56)
    rng = np.random.default_rng(11)
    L = int(2.6 * SR); tt = np.arange(L) / SR
    ir = rng.standard_normal((L, 2)) * np.exp(-tt / 0.7)[:, None]
    ir = sosfiltfilt(butter(2, 3500, "low", fs=SR, output="sos"), ir, axis=0); ir[:int(0.018 * SR)] = 0
    src = sosfiltfilt(butter(2, 160, "high", fs=SR, output="sos"), rest * fade(0.30, 0.56), axis=0)
    wet = np.stack([fftconvolve(src[:, c], ir[:, c]) for c in range(2)], 1)
    wet *= 0.6 * np.sqrt((src[:int(0.3 * SR)] ** 2).mean()) / (np.sqrt((wet[:int(0.5 * SR)] ** 2).mean()) + 1e-12)
    f0 = int(round(CUT * SR)); tail = np.zeros((len(out) - f0, 2))
    tail[:min(hn, len(tail))] += dry[:len(tail)]
    m = min(len(wet), len(tail)); tail[:m] += wet[:m]
    out[f0:] += tail
    out[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))[:, None]
    os.makedirs(os.path.join(PROJ, "renders/us_reel/audio"), exist_ok=True)
    sf.write(os.path.join(PROJ, "renders/us_reel/audio/music.wav"), out.astype(np.float32), SR, subtype="FLOAT")
    beats = [round(k * BEAT, 3) for k in range(int(END / BEAT) + 1)]
    json.dump(dict(fps=30, duration=END, frames=int(round(END * 30)), bpm=100.0, beat=BEAT,
                   drop1=4.8, silence1=[3.606, 4.785], breakdown=24.0, silence2=[32.403, 33.585], drop2=33.6, final=CUT,
                   beats=beats, bars=[b for i, b in enumerate(beats) if i % 4 == 0],
                   claps=[b for i, b in enumerate(beats) if i % 2 == 1 and 4.8 <= b < 24.0 or (i % 2 == 1 and 33.6 <= b < 36.0)],
                   note="reel seconds; 100 BPM so every beat is exactly 18 frames. Claps on beats 2 and 4 while the beat plays."),
              open(os.path.join(HERE, "beats.json"), "w"), indent=1)
    print("music.wav", END, "s")


if __name__ == "__main__":
    main()
