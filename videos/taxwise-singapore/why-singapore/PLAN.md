# "Why Singapore?": a fully graphical Instagram Reel for TaxWise Consultants

A 40.0 s vertical reel (1080x1920, 30 fps). There is no footage and no voice, only motion graphics. It is cut to
the instrumental the client supplied: Metro Boomin, "Superhero (Heroes & Villains)".

The brief from TaxWise:
- why Singapore is the best place to do business right now;
- how TaxWise (now in Singapore) helps you set up there;
- short, informative and very effective;
- a hook that holds people in the first seconds;
- 36-42 s, built to Instagram's layouts and metrics.

## The idea: one gold ring, one unbroken shot
After the reveal, a thin gold ring hands over from scene to scene, and every cut is a match cut on it. The ring
becomes, in turn:
- a #1 medal;
- a tax gauge (17%, then ~6.4% for start-ups);
- 0%, twice;
- a 100% ownership dial;
- a stopwatch;
- the globe;
- a AAA seal;
- finally the TaxWise shield.

The palette is the client's: midnight navy, champagne gold, ivory, and a touch of their royal blue.

## Instagram: what the edit is built for
**Retention: the hook, and watching to the end.**
- Instagram's head, Adam Mosseri, names watch time, likes per reach and sends per reach as the top ranking
  signals (January 2025).
- The first frame is already a moving, readable question.
- A countdown (#3, #2, #1 scrambling) runs into silence, and the answer lands on the drop at 4.1 s.
- "5 REASONS WHY ↓" opens a loop, and a five-part progress bar shows how much is left.

**Sends.** The end card asks: "Know a founder going global? Send them this."

**Layout and safe zones.**
- Everything that must be read sits in y 300-1430 and x 70-1010, clear of the app's top bar, the caption and
  username block, and the button rail.
- Type is large: numbers 200-260 px, heads 64-80 px, nothing under 22 px.
- Every line holds for at least 0.8 s.

**Cover.**
- A dedicated 1080x1920 cover, with the title inside the 3:4 profile-grid crop (y 240-1680) and the 1:1 crop.
- Ships as `renders/sg_reel/deliver/TAXWISE_Why_Singapore_cover.jpg`.

**Delivery specs.**
- H.264 High, 1080x1920, 30 fps, BT.709, AAC 48 kHz, faststart.
- Loudness: -14 LUFS, -1 dBTP.
- Under 90 s.

**Caption.** Keyword-rich (Instagram search reads captions and on-screen text), with at most 5 hashtags:
Instagram capped hashtags at five in December 2025. A draft ships with the deliverables.

## Every claim, and its source (checked December 2026)
| On screen | Source |
|---|---|
| #3 Switzerland, #2 Hong Kong, #1 Singapore: "World Competitiveness Ranking · IMD 2026" | IMD World Competitiveness Ranking 2026 (70 economies, published 18 June 2026); EDB; Swiss government (kmu.admin.ch) |
| #1 freest economy | Heritage Foundation, 2026 Index of Economic Freedom: Singapore first, score 84.4 |
| 17%, flat rate for local and foreign companies | IRAS, Corporate Income Tax rate |
| ~6.4% effective on the first S$200K for start-ups | IRAS Start-up Tax Exemption: 75% of the first S$100K and 50% of the next S$100K exempt, for the first 3 YAs of qualifying companies. S$12,750 tax on S$200K = 6.375% (before any YA rebate). |
| 0% capital gains tax | IRAS: capital gains are not taxable (facts and circumstances decide capital vs revenue) |
| 0% tax on dividends | IRAS: one-tier dividends paid by Singapore resident companies are not taxable for shareholders |
| 100% foreign ownership | ACRA: companies may be wholly foreign-owned; at least one director must be ordinarily resident in Singapore (also on screen) |
| Registration usually approved within 15 minutes | GoBusiness Singapore: usually approved within 15 minutes after the fee is paid, when no referral to another agency is needed (also on screen) |
| ~100 jurisdictions with tax agreements | IRAS: DTAs, limited DTAs and exchange-of-information arrangements with around 100 jurisdictions |
| 29 free trade agreements | MTI: an extensive network of 29 implemented FTAs (page updated 18 March 2026); EDB also says 29 |
| AAA from S&P, Moody's (Aaa) and Fitch | Monetary Authority of Singapore, credit rating page |
| TaxWise: 30+ in-house specialists; finance, taxation, payroll, compliance, advisory; Bangalore, Chennai, Singapore; twchartered.com | The client (their earlier Singapore reel) |

## The music edit (`tools/music_edit.py`)
- The track is 116.70 BPM (measured over 160 beats): a beat is 0.514 s, a bar 2.057 s.
- Its drop is at 8.335 s, after exactly one beat of silence.
- The edit has three parts:
  - **reel 0-36.503:** song 4.222-40.725, the last two bars of the intro (with the silence), then two full
    8-bar phrases of the beat;
  - **36.503-37.000:** silence, the phrase's last beat muted (the song's own stop gesture);
  - **37.000-40.000:** the drop's 808 and chord again, cut before its snare, with a dark hall tail ringing out
    under the logo.
- `beats.json` has every beat, downbeat and snare in reel time.

## Storyboard
| reel s | scene | on screen |
|---|---|---|
| 0.00-4.10 | `why_hook` | **WHERE SHOULD YOU BUILD YOUR BUSINESS IN 2026?** IMD 2026 countdown: #3 SWITZERLAND (2.06), #2 HONG KONG (2.57), #1 scrambling (3.09). It freezes in the silence (3.60). |
| 4.10-8.23 | `why_reveal` | **SINGAPORE** slams on the drop. #1 MOST COMPETITIVE ECONOMY (IMD 2026), #1 FREEST ECONOMY (Heritage 2026), 5 REASONS WHY ↓. The #1 medal grows into the ring. |
| 8.23-12.33 | `why_tax` | **01 LOW TAX.** 17%, flat rate for local and foreign companies. Just starting up? ~6.4% effective on your first S$200K. |
| 12.33-16.47 | `why_zero` | **02 KEEP WHAT YOU EARN.** 0% capital gains tax, then 0% tax on dividends. |
| 16.47-20.57 | `why_start` | **03 START FAST.** 100% foreign ownership, then a stopwatch: registration usually approved within 15 minutes. |
| 20.57-24.67 | `why_global` | **04 GO GLOBAL.** The globe, arcs from Singapore: ~100 jurisdictions with tax agreements, 29 FTAs. |
| 24.67-28.80 | `why_aaa` | **05 ROCK-SOLID.** A AAA seal stamps: S&P AAA, Moody's Aaa, Fitch AAA. |
| 28.80-34.97 | `why_taxwise` | The ring becomes the TW shield. READY TO SET UP IN SINGAPORE? NOW IN SINGAPORE. A checklist on the beat: company incorporation, accounting & payroll, tax & GST filing, compliance, India ↔ Singapore advisory; 30+ in-house specialists. |
| 34.97-40.00 | `why_end` | LET'S BUILD YOUR SINGAPORE BUSINESS. DM US "SINGAPORE" / twchartered.com. Everything is sucked in during the stop, then the logo lockup explodes out on the final hit (37.0). "Know a founder going global? Send them this." |

## How it's built
- **Scenes:** nine HyperFrames compositions in `slots/why_*`, built from `BRIEF.md` and `SPEC_*.md` on a
  shared kit in `design/`:
  - `why-bg.js`: one background, a pure function of reel time, so every cut is seamless;
  - `why-ring.js`: the ring;
  - `why.css`: the layout grid and type.
- **Compositor (`tools/composite.py`):**
  - joins the scenes;
  - draws the watermark and the progress bar;
  - adds the beat-locked hits: the drop and the final hit (flash, shake, chromatic kick, zoom punch, zoom
    blur), a punch on every downbeat, and a tick on every snare;
  - finishes with a gold bloom, a vignette and grain.
- **Sound (`tools/mix.py`):** the music edit plus the SFX library on every cue, mastered to -14 LUFS and
  -1 dBTP. A version without the music ships too: Instagram can mute licensed music on business accounts, and
  it lets the client add the track in the app instead.

## Rebuild
`why-singapore/build.sh` (the inputs, the song and the SFX audio, are kept out of git: the repo is public).
