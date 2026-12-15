# SPEC D: the brand (`why_taxwise`, `why_end`)

Read `why-singapore/BRIEF.md` first. You own the payoff:
- the ring becomes **the TaxWise shield**;
- the services tick off on the beat;
- the call to action lands;
- after the music's one-beat stop, **the logo slams on the final hit**.

The client loved a previous reel where their logo animation was the signature: make these logo moments
iconic. Reference implementations of the TW mark assembling, drawing on and shining:
- `slots/end_card/index.html`;
- `slots/singapore_slam/index.html`.

Read them and reuse what's good (copy code, not files across slots).

**Wordmark rules:**
- **TAXWISE** in Montserrat 700, ivory, letter-spacing ~0.12em;
- over **CONSULTANTS** in Montserrat 500, gold, ~0.42em.

**Mark rules:** gold metal (or ivory) on navy. Never stretch or recolour it, and never hide its shape.

## 1. `why_taxwise`: frames 864-1048 (185), T0 = 28.800000, DUR = 6.166667
- Beats (global/local):
  - 29.305/0.505, 29.819/1.019§, 30.333/1.533;
  - 30.847/2.047\*, 31.361/2.561, 31.875/3.075§, 32.390/3.590;
  - 32.904/4.104\*, 33.418/4.618, 33.932/5.132§, 34.446/5.646;
  - 34.960/6.160\* is the cut to `why_end`.

**Copy, exactly:**
- head: **READY TO SET UP IN SINGAPORE?** ("SINGAPORE?" in gold);
- wordmark: **TAXWISE** / **CONSULTANTS**;
- chip: **NOW IN SINGAPORE** (with a pin icon);
- card title: **WE SET YOU UP, END TO END**;
- checklist:
  - **Company incorporation**
  - **Accounting & payroll**
  - **Tax & GST filing**
  - **Compliance**
  - **India ↔ Singapore advisory**
- badge: **30+ IN-HOUSE SPECIALISTS**.

**Direction:**
- **0.000:** the HANDOFF STATE.
  - The ring **becomes the shield**: it tightens and glows while the TW mark assembles inside it at
    (540, ~860), ~380 px wide, in gold metal. The T drops from above at 0.25, the W rises at 0.35, and
    the diamond pops at **0.505** with a glint.
  - The ring dissolves into a soft halo behind the mark.
  - The head enters at 0.05-0.45: Montserrat 800 ivory ~70 px, two lines, y ~400-560.
- **1.019 (snare):**
  - the wordmark rises under the mark (y ~1130-1250);
  - the **NOW IN SINGAPORE** chip pops at ~y 1320: a glass pill, gold pin, with a pulse ring;
  - a shine sweeps across the mark at ~1.3.
- **2.047 (downbeat):** the mark and wordmark shrink and fly up into a compact header lockup (mark ~120 px
  plus a one-line wordmark, centred, y ~330-470), and the head clears.
  - A **glass card** rises from below with a 3D tilt that settles: x 90-990, y ~560-1400, the `.tw-glass`
    look with a gold edge.
  - Its title, **WE SET YOU UP, END TO END**, is Montserrat 700 gold tracked caps ~34 px.
- **Checklist:** each row lands on a beat: **2.561, 3.075, 3.590, 4.104, 4.618**.
  - A gold check-circle draws on (stroke) with a tiny pop.
  - The item text slides in: Montserrat 700 ivory ~50 px. The "↔" is an SVG double arrow.
  - Rows are ~125 px apart, starting ~y 720.
  - Already-ticked rows stay fully legible.
- **5.132 (snare):** all five checks flash gold at once. The **30+ IN-HOUSE SPECIALISTS** badge pops at the
  card's foot (~y 1330): a gold-outlined pill, Montserrat 800 ~32 px.
- **5.646-6.167:** the card tips away and zooms toward camera with blur (a whip), clearing to the shared
  background with only a few gold particles. Design `why_end`'s first frame to continue from it.

## 2. `why_end`: frames 1049-1199 (151), T0 = 34.966667, DUR = 5.033333
- Beats (global/local):
  - 34.960/-0.007\* (on your frame 0), 35.474/0.508, 35.988/1.022§;
  - **36.503/1.536: the music stops dead (silence)**;
  - **37.000/2.033: THE FINAL HIT**, a huge 808 and chord ringing out to 40.0.

**Copy, exactly:**
- CTA line: **LET'S BUILD YOUR** / **SINGAPORE BUSINESS**;
- the big CTA: **DM US “SINGAPORE”** (curly quotes), with a small line under it: **or visit twchartered.com**;
- the logo lockup:
  - the TW mark;
  - **TAXWISE** / **CONSULTANTS**;
  - a hairline;
  - **BANGALORE · CHENNAI · SINGAPORE** (SINGAPORE in gold, with a tiny pin);
  - **twchartered.com**;
- the share line (Cormorant Garamond italic 500): *Know a founder going global? Send them this.*

**Direction:**
- **0.000:** the CTA line lands: Montserrat 800 ivory ~76 px, y ~560-740, a masked rise. "SINGAPORE
  BUSINESS" can be gold.
- **1.022 (snare):** **DM US “SINGAPORE”** lands big inside a glowing glass pill at y ~880-1000:
  - Montserrat 900 gold metal ~84-92 px;
  - a small paper-plane icon (SVG);
  - a pulse ring around the pill.
  - **or visit twchartered.com** (Montserrat 600, ivory-dim, ~38 px) sits at ~y 1080.
- **1.536-2.033 (the silence):** everything is **sucked inward**:
  - scale down toward the centre with blur and darkening, like an inhale;
  - a thin gold ring (the film's ring, one last time) contracts to a single bright point at (540, 760);
  - at 2.00 the frame is nearly empty, with just that point of light.
- **2.033 (FINAL HIT):** the point **explodes into the logo lockup**:
  - a light burst and a shockwave;
  - the TW mark assembles fast (T, W, diamond staggered ~0.04 s), gold metal, ~400 px wide, centred at
    (540, ~720);
  - **TAXWISE** (~88 px) at y ~1000 and **CONSULTANTS** (~32 px) at y ~1075, rising in by 2.25;
  - the hairline draws out at 2.30;
  - **BANGALORE · CHENNAI · SINGAPORE** (Montserrat 600 ~30 px tracked) at ~y 1150, landing at 2.40;
  - **twchartered.com** (Montserrat 600 ~38 px ivory) at ~y 1225, landing at 2.50;
  - a shine across the mark at 2.60.
  - The compositor adds the white flash and shake on 37.000.
- **2.90:** the share line fades up at ~y 1340 (~44 px, ivory-dim).
- **2.9-5.033:** hold:
  - a slow push-in (1.00 → 1.03);
  - drifting gold dust;
  - the mark's glow breathing gently.
  - Nothing new after ~3.0. Let it breathe; the music rings out.

## Report
Per scene: the frame count and the cue list (reel times), as in the brief. Include:
- the mark assembly (T, W, diamond, glint);
- the shine;
- the chip and its pulse;
- the fly-up;
- the card rise;
- each check (exact times);
- the flash-all and the badge;
- the whip-out;
- the CTA landings;
- the pulse ring;
- the suck-in (start/end);
- the final-hit explosion;
- each lockup line;
- the shine;
- the share line.
