# "5 tax moves before midnight": US year-end reel for TaxWise Consultants

A 38.6 s vertical reel (1080x1920, 30 fps). It is fully graphical, with no voice. It is cut to the client's
"Ric Flair Drip" instrumental (a re-production). Its subject: the US tax year ends Dec 31, how to plan your filing,
and how TaxWise helps.

The brand system is the "Why Singapore?" reel's (navy, gold metal, ivory; Montserrat and Cormorant), with a new
motif: **the clock**. Midnight on Dec 31 is the deadline, and the moves are what to do before it strikes.

## The music edit (`tools/music_edit.py`)
- The track is exactly 100 BPM: a beat is 0.600 s (18 frames), a bar 2.400 s. The edit uses the song's own form:

| reel | song | what |
|---|---|---|
| 0.0-3.6 | 62.48-66.08 | breakdown: bells, bass swell |
| 3.6-4.8 | 66.08-67.28 | two beats of silence |
| **4.8** | 67.28 | **the drop**: 8 bars of beat |
| 24.0-32.4 | 86.48-94.88 | the breakdown again |
| 32.4-33.6 | 94.88-96.08 | silence |
| **33.6** | 96.08 | **the second drop**: one bar |
| 36.0-38.6 | 98.48- | the last 808, cut before its clap, ringing out in a dark hall |

## Storyboard
| reel s | scene | on screen |
|---|---|---|
| 0.0-6.0 | `us_open` | MOST TAX-SAVING MOVES EXPIRE ON, then a calendar tearing to **DEC 31**, US TAX YEAR 2026. In the silence the clock reads 11:59 PM, ticking. On the drop, midnight strikes: **5 MOVES TO MAKE BEFORE MIDNIGHT**. |
| 6.0-9.6 | `us_moves` 1 | MAX YOUR 401(k): **$24,500**. 2026 limit, +$8,000 if 50+ (+$11,250 at 60-63); it runs through payroll. |
| 9.6-13.2 | `us_moves` 2 | HARVEST YOUR LOSSES: **$3,000** of net losses can cut taxable income. Losses offset gains first; 30-day wash-sale rule. |
| 13.2-16.8 | `us_moves` 3 | GIVE BEFORE DEC 31: **$1,000**. A charity deduction without itemizing, $2,000 joint; new from 2026, cash gifts, not DAFs. |
| 16.8-20.4 | `us_moves` 4 | PAY YOUR Q4 ESTIMATE: **JAN 15**, the final 2026 estimated payment. |
| 20.4-24.0 | `us_moves` 5 | ACCOUNTS OUTSIDE THE US? **$10,000** combined, any time in 2026, means filing an FBAR (due Apr 15, 2027, auto-extended to Oct 15). |
| 24.0-33.6 | `us_brand` | 2026 RETURNS DUE **APRIL 15, 2027**. Bonus: IRA & HSA contributions still count until then. The TW shield: TAXWISE HAS YOU COVERED, with a checklist (year-end tax planning, federal & state returns, FBAR & FATCA reporting, India ↔ US cross-border tax). DM US "TAX" / twchartered.com. In the silence, everything is sucked into a point of light. |
| 33.6-38.6 | `us_end` | The logo lockup explodes out of the point on the drop: BANGALORE · CHENNAI · SINGAPORE, twchartered.com. "Tag the friend who always files last-minute." |

## Every number, and its source (checked December 2026)
| On screen | Source |
|---|---|
| 401(k) $24,500; +$8,000 at 50+; +$11,250 at 60-63; IRA $7,500 | IRS news release IR-2025-111 (13 Nov 2025) and Notice 2025-67 |
| Up to $3,000 of net capital losses against other income; 30-day wash-sale rule | IRS Topic 409 (statutory; $1,500 if married filing separately) |
| $1,000 / $2,000 charitable deduction for non-itemizers from tax year 2026; cash to qualified charities, not donor-advised funds | IRS ("permanent charitable contribution deduction begins…"), Topic 506, Publication 505 (2026) |
| Q4 2026 estimated payment due Jan 15, 2027 | IRS Form 1040-ES (2026) |
| FBAR: foreign accounts above $10,000 combined at any time in the year; due Apr 15, auto-extended to Oct 15 | IRS and FinCEN (FinCEN Form 114) |
| HSA $4,400 self / $8,750 family; 2026 contributions count until Apr 15, 2027 | IRS Rev. Proc. 2025-19; Publication 969 (2026) |
| 2026 returns due April 15, 2027 | IRS (Publication 969 (2026): "the unextended filing deadline, April 15, 2027") |
| TaxWise's US services | to be confirmed by the client before posting |

## Build
- **Scenes:** four HyperFrames compositions in `slots/us_*`, from `BRIEF.md` and `SPEC_*.md`, on the shared kit:
  - `design/us-bg.js`: the shared background re-timed to this music;
  - `design/why-ring.js`: the ring and clock face;
  - `design/why.css`.
- **Compositor:** `tools/composite.py`, for the top bar and the beat hits.
- **Mix:** `tools/mix.py`, the SFX library on every cue, mastered to -14 LUFS and -1 dBTP.
- **Rebuild:** `us-tax/build.sh`.
