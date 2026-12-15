# SPEC B: reasons 1-3 (`why_tax`, `why_zero`, `why_start`)

Read `why-singapore/BRIEF.md` first. You own the heart of the ring idea: one gold gauge that reads 17%, drains
toward ~6.4%, slams to 0%, flips to 0% again, fills to 100%, and then becomes a stopwatch. The three scenes are
one continuous move.
- Design your two internal handoffs (tax→zero, zero→start) so they match exactly.
- `why_tax` starts from, and `why_start` ends on, the brief's **HANDOFF STATE**.

**The shared layout (why.css):**
- kicker y 330;
- head y 410-560;
- number inside the ring (centre 540, 880; r 300);
- label y 1215;
- foot y 1370.

The big number inside the ring:
- Montserrat 900, gold metal, 220-250 px;
- `%` and `MIN` smaller (~45% size, baseline-aligned);
- tabular figures, so the roll never jitters sideways;
- decimals render as "6.4".

Rolls ease out (power3/expo) and **land on the stated beat with a punch**:
- scale 1.08 → 1;
- a gold glow flare on the gauge's head;
- a short light sweep across the number.

The kicker:
- "01" in gold Montserrat 800;
- the word in tracked ivory caps;
- it slides in with a hairline.

Make each reason feel different despite the shared layout: different camera moves (slow push, a tilt, a
pull) and different number transitions (roll, slam, flip).

## 1. `why_tax`: frames 247-369 (123), T0 = 8.233333, DUR = 4.100000
- Beats (global/local): 8.740/0.507, 9.254/1.021§, 9.768/1.535, 10.282/2.049\*, 10.797/2.563, 11.311/3.077§,
  11.825/3.591. The next downbeat, 12.339 (local 4.106), is the cut to `why_zero`.

**Copy, exactly:**
- kicker: **01** + **LOW TAX**.
- First state:
  - head **CORPORATE TAX**;
  - number **17%**;
  - label **FLAT RATE · LOCAL & FOREIGN COMPANIES**;
  - foot *Source: IRAS*.
- Second state:
  - head **JUST STARTING UP?**;
  - number **6.4%**, with a small "~" before it;
  - label **EFFECTIVE RATE ON YOUR FIRST S$200K\***;
  - foot *\*Start-up Tax Exemption (first 3 YAs, qualifying companies): 75% of the first S$100K and 50% of
    the next S$100K are exempt. Source: IRAS*.

**Direction:**
- **0.000:** the handoff ring.
  - The gauge track fades in (0-0.25).
  - The kicker and head enter (0.02-0.4).
  - The gauge sweeps 0 → 0.17 while the number rolls 0 → 17.
  - **17% lands at 1.021** (snare).
- **1.021:** the label lands (masked rise) and the foot fades in.
- **2.049 (downbeat):** the head flips to JUST STARTING UP? (a 3D flip on X, or a mask swap).
  - The gauge **drains** 0.17 → 0.064 while the number rolls down to 6.4.
  - It lands at **3.077** (snare). The label and foot swap on 2.30-2.6.
- **3.59-4.100:** the number rolls down fast toward 0 with motion blur and the gauge drains with it. Hand
  over to `why_zero`, whose first frame is the 0% slam.

## 2. `why_zero`: frames 370-493 (124), T0 = 12.333333, DUR = 4.133333
- Beats (global/local): 12.339/0.006\*, 12.853/0.520, 13.367/1.034§, 13.881/1.548, 14.395/2.062\*,
  14.909/2.576, 15.424/3.090§, 15.938/3.604. The next is 16.452/4.119\*, the cut to `why_start`.

**Copy, exactly:**
- kicker: **02** + **KEEP WHAT YOU EARN**.
- First state:
  - head **CAPITAL GAINS TAX**;
  - number **0%**;
  - label **SINGAPORE DOESN'T TAX CAPITAL GAINS**.
- Second state:
  - head **TAX ON DIVIDENDS**;
  - number **0%**;
  - label **DIVIDENDS ARE TAX-FREE FOR SHAREHOLDERS**.
- foot: *Capital gains are generally not taxed; one-tier dividends from Singapore companies are tax-exempt.
  Source: IRAS*.

**Direction:**
- **0.006:** **0% SLAMS** into the empty ring:
  - the biggest punch of the three scenes: scale from 1.6 with blur → 1;
  - the ring rim flares gold once;
  - a soft shockwave inside the ring.
  - The kicker and head land with it.
- **1.034:** the label lands.
- **2.062 (downbeat):** the number does a crisp **3D flip** (rotateX through 360°, with motion blur at the
  half-way point) and comes back as the second 0%. The head and label swap with it.
- **3.090:** the foot fades in.
  - The second 0% gets a light sweep.
  - Then, 3.60-4.133, the number and text clear and the **gauge begins to fill** from 12 o'clock (to ~0.12
    at your last frame).
  - `why_start` continues that fill on its first frame.

## 3. `why_start`: frames 494-616 (123), T0 = 16.466667, DUR = 4.100000
- Beats (global/local): 16.966/0.499, 17.480/1.013§, 17.994/1.528, 18.508/2.042\*, 19.022/2.556, 19.537/3.070§,
  20.051/3.584. The next is 20.565/4.098\*, the cut to `why_global`.

**Copy, exactly:**
- kicker: **03** + **START FAST**.
- First state:
  - head **FOREIGN OWNERSHIP**;
  - number **100%**;
  - label **OWN ALL OF YOUR SINGAPORE COMPANY**;
  - foot *At least one director must be ordinarily resident in Singapore. Source: ACRA*.
- Second state:
  - head **COMPANY REGISTRATION**;
  - number **15** with a small **MIN**;
  - label **USUALLY APPROVED WITHIN 15 MINUTES\***;
  - foot *\*After the fee is paid, when no referral to another agency is needed. Source: GoBusiness
    Singapore*.

**Direction:**
- **0.000-1.013:** the gauge keeps filling (from your `why_zero` handoff) to a **full circle**. The number
  rolls to 100 and **100% lands at 1.013** (snare).
  - When the circle closes, the whole ring glows once.
  - The kicker, head and label land.
- **2.042 (downbeat):** the ring **becomes a stopwatch**:
  - a crown button extrudes at the top (above y 580);
  - 60 minute ticks (12 long) draw on inside the rim, clockwise;
  - the gauge resets to 0;
  - a slim gold hand sweeps from 12 o'clock to **3 o'clock** (15 min on a 60-min dial), with the gauge
    filling behind it (0 → 0.25);
  - the number rolls to **15 MIN**, landing on **3.070** (snare) with a "tick".
  - The head, label and foot swap at about 2.1-2.4.
- **3.584-4.100:** the stopwatch retracts: the ticks un-draw, the crown sinks, the hand and gauge drain and
  the text clears. Your **last frame is exactly the HANDOFF STATE**.

## Report
Per scene: the frame count and the cue list (reel times), as in the brief. Include:
- every roll (start and land);
- every slam, flip and label landing;
- the full-circle close;
- the stopwatch build (crown, ticks, hand sweep start/end);
- each footnote's appearance;
- the handoffs.
