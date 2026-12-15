# SPEC F: the 5 moves (`us_moves`), frames 180-719 (540), T0 = 6.0, DUR = 18.000000

Read `us-tax/BRIEF.md` first. One composition, five moves, each **6 beats = 3.6 s = 108 frames**, on the full
beat (808s; claps on beats 2 and 4). This is the information core.
- Each move must be instantly scannable: the **big number is the hero**.
- Make all five share one strong layout, but give each a different number entrance and its own small icon
  animation.

**Timing:**
- Move *n* (1-5) starts at reel **6.0 + 3.6(n-1)**: 6.0, 9.6, 13.2, 16.8, 20.4.
  - Its local beats are +0.0, +0.6, +1.2, +1.8, +2.4, +3.0. A downbeat is at reel 7.2, 9.6, 12.0 … (every
    2.4 s), and each move start is either a downbeat or a clap.
- **Within each move:**
  - **+0.0:** a whip-in transition (the previous move whips out on +3.3-3.6), and the head lands;
  - **+0.0 → +0.6:** the big number rolls or slams in and **lands at +0.6**;
  - **+1.2:** the label lands;
  - **+1.8:** the footnote and the icon's accent beat;
  - **+3.0:** a light sweep across the number;
  - **+3.3-3.6:** whip-out.

**Layout** (why.css grid):
- **The kicker, at y 330:** **MOVE 1** + "/5", gold Montserrat 800 + ivory.
  - A small gold **clock icon** on the kicker's left shows the minute hand advancing one notch per move:
    11:55, 11:56, 11:57, 11:58, 11:59.
- **The head**, y ~410-560.
- **The big number** in the centre, around y 760-1000.
- **An icon or visual** (~220-300 px) is optional, above or around the number, or as a background element:
  - Move 1: coins stacking or a jar filling;
  - Move 2: a falling chart line that turns into a rising one;
  - Move 3: a hand and a heart;
  - Move 4: a calendar flipping to 15;
  - Move 5: a globe with a bank.
- **The label** at y ~1215 and **the foot** at y ~1360-1420.
- Keep y 255-312 clear: the compositor's progress bar goes there.

## Copy, exactly
1. **6.0, MOVE 1/5:**
   - head **MAX YOUR 401(k)**;
   - number **$24,500**;
   - label **2026 LIMIT · +$8,000 IF YOU'RE 50+**;
   - foot *Ages 60-63: +$11,250. Contributions come out of your paycheck, so set them up before your last 2026
     payday. Source: IRS*.
2. **9.6, MOVE 2/5:**
   - head **HARVEST YOUR LOSSES**;
   - number **$3,000**;
   - label **OF NET LOSSES CAN CUT YOUR TAXABLE INCOME**;
   - foot *Losses offset your gains first; the rest carries forward. Mind the 30-day wash-sale rule. Source:
     IRS*.
3. **13.2, MOVE 3/5:**
   - head **GIVE BEFORE DEC 31**;
   - number **$1,000**;
   - label **CHARITY DEDUCTION, NO ITEMIZING NEEDED · $2,000 JOINT**;
   - foot *New from tax year 2026: cash gifts to qualified charities (not donor-advised funds). Source: IRS*.
4. **16.8, MOVE 4/5:**
   - head **PAY YOUR Q4 ESTIMATE**;
   - number **JAN 15**;
   - label **FINAL 2026 ESTIMATED TAX PAYMENT**;
   - foot *Self-employed, investors, landlords: pay on time to avoid underpayment penalties. Source: IRS Form
     1040-ES*.
5. **20.4, MOVE 5/5:**
   - head **ACCOUNTS OUTSIDE THE US?**;
   - number **$10,000**;
   - label **COMBINED, ANY TIME IN 2026 = FILE AN FBAR**;
   - foot *FinCEN Form 114: due Apr 15, 2027, automatically extended to Oct 15. Source: IRS*.

Number styling:
- Montserrat 900, gold metal, 180-230 px; the "$" and "," at ~60-70% size.
- **JAN 15** is a date, so treat it like a calendar slam rather than a roll.

## Direction
- **Rolls:** tabular figures with no width jitter. The number **lands on +0.6 with a punch** (1.08 → 1) and a
  flare.
- **Variety:**
  - Move 1: a fast odometer roll up;
  - Move 2: the number drops in from above with a bounce;
  - Move 3: it slams from big to small;
  - Move 4: a 3D calendar flip;
  - Move 5: it rolls up with a globe spin.
- **Transitions:** whip transitions between moves, alternating vertical and horizontal, each with strong
  directional blur, so each change feels like a beat drop.
- **The last move** ends at 24.0 (the music drops into a calm breakdown). Its whip-out leaves the background
  nearly clear on the final 3 frames. The next scene builds the TaxWise shield from there.

## Report
The frame count and the cue list (reel seconds) for every move. Include:
- the whip-in and whip-out;
- the head landing;
- the roll start and land;
- the label;
- the foot;
- the icon accents;
- the sweep;
- the clock-notch advance.
