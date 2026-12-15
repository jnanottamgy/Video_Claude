# SPEC A: the opening (`why_hook`, `why_reveal`)

Read `why-singapore/BRIEF.md` first. You own the **first 8 seconds**: the hook and the drop. On Instagram these
decide everything. If the first two seconds don't stop the scroll, nothing else matters. The very first frame
must already be a strong, moving, readable image (never an empty navy, never a fade-in from black).

## 1. `why_hook`: frames 0-122 (123), T0 = 0.0000, DUR = 4.100000
- Music: the intro. A dark, heroic synth/choir pad with no drums, rising tension.
  - Beats (global = local): 0.000\* 0.514 1.028 1.542 2.056\* 2.571 3.085.
  - **3.599-4.113 is total silence.** The drop is at 4.113, one frame after your last frame.

**Copy, exactly:**
- the question: **WHERE SHOULD YOU** / **BUILD YOUR BUSINESS** / **IN 2026?**;
- the list header: **WORLD COMPETITIVENESS RANKING · IMD 2026**;
- the rows: **#3 SWITZERLAND**, **#2 HONG KONG**, and **#1**, whose name is a scramble.

**Direction:**
- **Background element:** a huge gold dot-matrix globe, partly below the frame, slowly turning: the world
  as a horizon.
  - Its centre is about (540, 1750) and its radius about 900. Fine halftone dots, gold at 35-55%, with a
    royal-blue atmosphere rim.
  - Reuse/adapt `slots/globe/` (d3-geo orthographic + its precomputed land dots in
    `assets/globe-data.js`; copy what you need).
  - It turns a few degrees per second, and **whips** faster at 3.085 (the spin accelerates), as if the
    world is being searched.
  - In the silence (3.599-4.100) it stops dead and dims to ~40%.
- **0.000-1.542, the question:** three lines of Montserrat 800-900 ivory, ~92-100 px, centred, around
  y 640-980.
  - Line 1 is **already mid-entrance on frame 0** (masked rise + blur resolving), fully legible by ~0.15 s.
  - Line 2 lands on 0.514, line 3 on 1.028.
  - Make **2026?** gold (`.why-gold`).
  - Each line arrives with a tiny punch (scale 1.04 → 1). The whole block drifts slowly toward camera.
- **1.542:** the question shrinks and flies up to become the screen title:
  - about y 330-470, ~52 px, two lines: WHERE SHOULD YOU BUILD / YOUR BUSINESS IN 2026?;
  - an expo ease, with a short blur.
  - At the same moment the list header fades/tracks in under it: Montserrat 600 tracked caps, gold, ~28 px,
    about y 520.
- **The countdown rows:** three glass cards, x 90-990, ~150 px tall, stacked at about y 640, 830 and 1020.
  - Each has a big rank on the left (Montserrat 900, gold metal, ~96 px) and a name (Montserrat 800,
    ivory, ~76 px).
  - Each slams in from the right with overshoot and motion blur, a thin gold hairline sweeping across it
    as it lands.
  - **2.056: #3 SWITZERLAND. 2.571: #2 HONG KONG.**
- **3.085: #1** slams in and is different:
  - a brighter gold border with an animated glow;
  - its name is a **letter scramble**: 9 slots of uppercase glyphs changing every frame (seeded PRNG),
    Montserrat 900 gold;
  - the #3/#2 rows dim to 35% and blur slightly;
  - a camera push (scale ~1.0 → 1.12, centred on the #1 card) begins.
- **3.599-4.100 (the silence):**
  - everything except the #1 card drops toward black (the background darkens by itself here);
  - the card's glow pulses once like a heartbeat;
  - the scramble **slows** (changes every 2, then 3, then 4 frames), like a slot machine about to stop.
  - At the last frame, the push has the #1 card's name centred at exactly **x 540, vertical centre
    y 760**, glyphs ~150 px tall (cap height), ~0.06em tracking, 9 slots spanning about x 95-985. Hand
    that position to `why_reveal`.

## 2. `why_reveal`: frames 123-246 (124), T0 = 4.1000, DUR = 4.133333
- Beats (global/local):
  - 4.113/0.013\* **DROP**;
  - 4.627/0.527, 5.141/1.041§, 5.655/1.555;
  - 6.169/2.069\*, 6.684/2.584, 7.198/3.098§, 7.712/3.612;
  - (8.226/4.126\*: the next scene's cut).

**Copy, exactly:**
- **SINGAPORE**;
- **#1 MOST COMPETITIVE ECONOMY**, with the source line *IMD World Competitiveness Ranking 2026*;
- **#1 FREEST ECONOMY**, with the source line *Heritage Index of Economic Freedom 2026*;
- **5 REASONS WHY ↓** (draw the arrow as SVG).

**Direction:**
- **Frame 0 = the scramble resolved:** SINGAPORE in exactly the hook's last-frame position and size (gold
  metal). Then **THE SLAM**, the loudest moment of the film:
  - the word punches 1.0 → 1.10 → 1.0 (back.out) with a gold-white light burst behind it;
  - a shockwave ring expands from (540, 760);
  - ~60 gold sparks burst outward (seeded physics, drag, fading);
  - light rays rotate slowly behind for the rest of the scene.
  - The compositor adds a flash, a shake and a chromatic kick on top; don't add your own white flash.
- **0.10:** a gold **#1 medallion** pops above the word:
  - a circle ~150 px diameter at (540, 560) with "#1" in navy-on-gold or gold-on-navy;
  - a shine sweep at 0.6.
- **0.25-1.6:** the Singapore skyline draws itself on, low in frame (baseline ~y 1500, decorative, ~45%
  opacity, gold single-weight line art) with a faint reflection.
  - Copy `slots/hook_behind/assets/skyline.js` (`sgSkylineSVG`, `sgSkylinePrep`: tween
    strokeDashoffset).
  - It must stay below the labels. It's atmosphere, not text.
- **1.041 (snare):** **#1 MOST COMPETITIVE ECONOMY**:
  - Montserrat 800 ivory ~50 px at about y 900;
  - its source line (Montserrat 500, ~24 px, ivory-dim) under it at ~y 960;
  - a masked rise.
- **2.069 (downbeat):** **#1 FREEST ECONOMY**, the same treatment at about y 1060, with its source line at
  ~y 1120.
- **3.098 (snare):** a glass pill **5 REASONS WHY ↓**, at about y 1250:
  - Montserrat 800 ~40 px gold;
  - the arrow bobs once;
  - this is the open loop that keeps people watching.
- **3.55-4.133, the handoff (make it gorgeous):**
  - the word, labels, pill and skyline collapse/fade out with a fast zoom-blur toward the centre;
  - the **#1 medallion** flies to (540, 880) and **expands into THE RING**: its disc dissolves, its rim
    becomes the thin gold ring.
  - The **last frame (local 4.100) is exactly THE HANDOFF STATE** from the brief.

## Report
Per scene: the frame count and the cue list (reel times), as in the brief. Include:
- the hook's line pops;
- the card slams;
- the scramble start, its slow-down and its end;
- the push;
- the drop slam;
- the shockwave;
- the medallion pop and shine;
- the skyline draw (start/end);
- each label's landing;
- the pill;
- the collapse and the ring forming.
