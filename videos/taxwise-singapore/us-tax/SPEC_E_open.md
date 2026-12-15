# SPEC E: the hook (`us_open`), frames 0-179 (180), T0 = 0.0, DUR = 6.000000

Read `us-tax/BRIEF.md` first. These 6 seconds decide whether anyone watches.
- **Frame 0 must already be a strong, moving, readable image:** no fade-in from black, no empty frame.
- The viewer must understand in under 2 s: *the US tax year ends Dec 31, and money is at stake.*

**Beats** (reel = local):
- 0.0\*, 0.6, 1.2, 1.8, 2.4\*, 3.0, 3.6. (The breakdown: bells and a deep bass swell, no drums.)
- **3.606-4.785: total silence.**
- **4.8\*: THE DROP** (the 808s and claps slam in), then 5.4 (clap).
- The next downbeat, 6.0, is the cut to `us_moves`.

**Copy, exactly:**
- the head: **MOST TAX-SAVING MOVES** / **EXPIRE ON**;
- the calendar:
  - header **DECEMBER 2026**;
  - its big day number flips through the days and lands on **31**;
  - the final state reads **DEC 31** (gold);
- under the calendar: **US TAX YEAR 2026**;
- in the silence, the clock reads **11:59 PM**;
- the drop title: **5 MOVES** / **TO MAKE BEFORE MIDNIGHT**.

## Direction
- **0.00:** the head is already rising (a masked rise, blur resolving).
  - Montserrat 800 ivory, ~78-86 px, two lines, centred at about y 420-560.
  - Line 2 lands at 0.6.
  - "EXPIRE ON" may be gold.
- **0.00-3.0, the calendar:** a premium tear-off desk calendar, centred around y 880, ~560 px wide.
  - A navy glass card with gold binding rings and a gold header band reading DECEMBER 2026.
  - Its big day number (Montserrat 900, gold metal, ~300 px) **flips and tears off** page after page:
    - each page peels away with a 3D curl and motion blur;
    - it starts slow and accelerates (1 → 31; you may skip numbers once fast);
    - it lands on **31** at **3.0** with a punch.
  - Then the calendar shows **DEC 31** in full. **US TAX YEAR 2026** (tracked caps, ~32 px, ivory-dim) sits
    under it at ~y 1215.
- **3.0-3.6:** hold, a light sweep across "31".
- **3.6-4.8 (the silence: make it tense):**
  - the calendar shrinks up and back a little;
  - a **gold clock face** (THE RING from `design/why-ring.js` is perfect: add 12 ticks and two hands)
    emerges behind or below it, reading **11:59 PM**;
  - the second hand **ticks once per beat**, at 3.6, 4.2 and the drop, toward 12;
  - the background is darker here by itself;
  - a slow push-in on the clock.
- **4.8 (THE DROP):** midnight strikes, the loudest moment of the opening.
  - The hands hit 12 with a **shockwave**, a gold light burst and sparks.
  - **5 MOVES** slams in: the "5" in Montserrat 900 gold, ~260 px, with "MOVES" beside or under it in ivory
    ~110 px.
  - **TO MAKE BEFORE MIDNIGHT** (tracked caps, gold, ~40 px) lands at **5.4** (the clap).
  - The calendar flies off with blur.
  - The compositor adds a flash and a shake on 4.8; don't add your own white flash.
- **5.7-6.0:** prepare the cut. Everything whips up and out with blur (a fast vertical whip), leaving the
  background clear on the last 1-2 frames. `us_moves` starts with its own whip-in.

## Report
The frame count and the cue list (reel seconds). Include:
- each page flip (or the flip run: start, accelerate, land);
- the 31 punch;
- the sweep;
- the clock's appearance;
- each tick;
- the midnight strike, the shockwave and the sparks;
- the 5 MOVES slam;
- the clap landing;
- the whip-out.
