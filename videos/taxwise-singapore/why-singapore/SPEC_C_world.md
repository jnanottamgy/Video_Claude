# SPEC C: reasons 4-5 (`why_global`, `why_aaa`)

Read `why-singapore/BRIEF.md` first. You own the two most "visual" reasons:
- the ring becomes **a living globe** with trade arcs firing out of Singapore;
- then it becomes **a AAA seal** that stamps.

Both scenes start from, and end on, the brief's **HANDOFF STATE** (the thin gold ring at (540, 880), r 300,
on the shared background, nothing else).

The kicker style matches the other reasons:
- y 330: "04" or "05" in gold Montserrat 800, then the word in tracked ivory caps;
- it slides in with a hairline.

## 1. `why_global`: frames 617-739 (123), T0 = 20.566667, DUR = 4.100000
- Beats (global/local): 21.079/0.512, 21.593/1.026§, 22.107/1.540, 22.621/2.055\*, 23.135/2.569, 23.650/3.083§,
  24.164/3.597. The next downbeat, 24.678 (local 4.111), is the cut.

**Copy, exactly:**
- kicker: **04** + **GO GLOBAL**;
- head: **BUILT FOR GLOBAL BUSINESS**;
- pin label: **SINGAPORE**;
- stat 1: **~100**, label **JURISDICTIONS WITH TAX AGREEMENTS**;
- stat 2: **29**, label **FREE TRADE AGREEMENTS**;
- foot: *Sources: IRAS (DTAs, limited DTAs and exchange-of-information arrangements with around 100
  jurisdictions); MTI (29 implemented FTAs, 2026)*.

**The globe:**
- **Rendering:** a d3 orthographic projection with **radius exactly 300 at (540, 880)**, so its limb is the
  ring.
  - Copy from `slots/globe/` the pieces you need: `lib/d3-geo.min.js` and the precomputed land dots in
    `assets/globe-data.js`. Read its `index.html` for how it draws them.
  - Use a `<canvas>`, redrawn in an `onUpdate` from the timeline's time only.
- **Land:** a fine **gold dot matrix**, brighter on the lit side.
- **Ocean:** a deep navy disc with a subtle inner gradient.
- **Rim and highlight:** a thin royal-blue atmosphere rim glow (the brand's blue, once) and a soft gold
  specular highlight.
- **Singapore:** at (103.82E, 1.35N).
  - Its pin is a gold dot with pulse rings.
  - The label is a small glass pill (Montserrat 700, ~26 px, tracked).
- **Arcs:** great-circle arcs (`d3.geoInterpolate`) **lifted above the surface**, so they rise out past the
  rim into the frame.
  - Each has a gold comet head and a fading tail.
  - Draw the front-hemisphere part only.
  - The destinations spread across the visible hemisphere: India, the Gulf, Europe, East Asia,
    Australia, Africa's east coast. Use real lon/lat points.

**Direction:**
- **0.000:** the handoff ring.
  - Over 0-0.45 the dots populate the disc from the centre outward, the ocean fills, and the rim glow
    rises.
  - The globe is already turning: from about lon 80 to centre Singapore by ~0.9, easing.
  - The kicker and head enter (0.05-0.45).
- **0.35:** the Singapore pin pops, with a pulse ring.
- **0.45-1.026:** the **first wave of arcs** launches from Singapore (about 10, staggered ~0.05 s).
  - At the same time stat 1 rolls 0 → 100.
  - **~100 lands at 1.026** (snare): Montserrat 900 gold ~150 px, with its label under it.
- **Stats layout:** two stats side by side under the globe:
  - stat 1 centred at x ~300, stat 2 centred at x ~780;
  - numbers about y 1195-1330, labels about y 1340-1410 (two lines, ~30 px, tracked, ivory-dim);
  - a thin gold vertical hairline between them.
  - Shift the foot down to ~y 1440 if needed, keeping it ≤ 1470.
- **2.055 (downbeat):** a second wave of arcs (about 8, some landing on earlier destinations, forming a
  web) and a slow camera tilt or push.
  - Stat 2 rolls 0 → 29 and **lands at 2.569**.
  - All arc heads flash once at 2.569.
- **3.083:** the foot fades in, and the network glows.
- **3.60-4.100:** the arcs retract into Singapore, the dots fade out from the limb inward, and the text
  clears. The **last frame is exactly the HANDOFF STATE**.

## 2. `why_aaa`: frames 740-863 (124), T0 = 24.666667, DUR = 4.133333
- Beats (global/local): 24.678/0.011\*, 25.192/0.525, 25.706/1.039§, 26.220/1.553, 26.734/2.068\*, 27.248/2.582,
  27.762/3.096§, 28.277/3.610. 28.791 (local 4.124) is the cut.

**Copy, exactly:**
- kicker: **05** + **ROCK-SOLID**;
- head: **CREDIT RATING**;
- the seal: **AAA**;
- chips: **S&P · AAA**, **MOODY'S · Aaa**, **FITCH · AAA**;
- label: **TOP RATING FROM ALL THREE AGENCIES**;
- foot: *Source: Monetary Authority of Singapore (MAS)*.

**Direction:**
- **0.011 (downbeat):** the ring **becomes a seal**:
  - a gold rosette edge (~48 rounded teeth) grows outward from the rim (r 300 → ~322) while turning a few
    degrees;
  - an inner hairline ring (r ~255) draws on;
  - a ring of tiny engraved dots sits between them, like a coin or a guilloche.
  - **AAA STAMPS** into the centre: Montserrat 900 gold metal ~190 px, from scale 2.2 with blur to 1, a
    hard stop with a tiny bounce, and a white-gold flash inside the seal.
- **0.525:** the kicker and head land.
- **1.039 (snare) / 1.296 / 1.553:** the three agency chips pop in, one per half-beat:
  - glass pills in a row centred on y ~1240, each ~300 px wide;
  - the agency in ivory Montserrat 700 ~28 px and the grade in gold Montserrat 900 ~34 px;
  - each with a small check or star icon (SVG).
- **2.068 (downbeat):** the label lands at about y 1310. The seal does a slow 3D tilt (rotateY ±10°) with a
  light sweep across AAA.
- **3.096:** the foot fades in (≈ y 1390).
- **3.62-4.133:** the teeth retract, the inner ring and dots un-draw, and AAA, the chips and the text clear.
  The **last frame is exactly the HANDOFF STATE**.

## Report
Per scene: the frame count and the cue list (reel times), as in the brief. Include:
- the globe build;
- the pin;
- each arc wave (start, and when the heads land);
- each roll (start and land);
- the network glow;
- the seal growth;
- the AAA stamp;
- each chip;
- the tilt and sweep;
- the retracts.
