# Scene builders' brief: "Beat the Dec 31 deadline", a TaxWise Consultants reel (US year-end tax planning)

You are building animated scenes for a **38.6 s Instagram Reel** (1080x1920, 30 fps).
- It is fully graphical: no footage, no presenter, no voice. Kinetic type and motion graphics carry it, over the
  client's music: a re-produced "Ric Flair Drip" instrumental (100 BPM, swaggering, hype).
- The client is **TaxWise Consultants**, a chartered accountancy and finance firm (Bangalore, Chennai, Singapore)
  that also handles US taxes.
- The topic: **the US tax year ends Dec 31, so here is how to plan your filing, and how TaxWise helps.** It is
  a paid campaign piece and has to look like a top motion studio made it.
- It is the sequel to their "Why Singapore?" reel and uses the same brand system. Its motif is new:
  **THE CLOCK.** Midnight on Dec 31 is the deadline. A gold clock face (the ring) counts down to midnight, and
  the moves are the things to do before it strikes.

## The film
Reel seconds. The music is **exactly 100 BPM**: a beat is 0.600 s = **18 frames**, a bar is 2.400 s = 72 frames.
- Downbeats are at 0, 2.4, 4.8 … While the beat plays, claps land on beats 2 and 4 (0.6 s after each
  downbeat, then every 1.2 s).
- **0-3.6:** a breakdown. Bells and a deep bass swell, no drums; tension.
- **3.606-4.785: TOTAL SILENCE** (two beats).
- **4.8: THE DROP.** The full beat (808s, claps, hats) runs to 24.0.
- **24.0-32.4:** a breakdown again, calmer (bells, no 808).
- **32.403-33.585: TOTAL SILENCE.**
- **33.6: THE SECOND DROP.** One bar of beat.
- **36.0:** a last 808 hit rings out to 38.6.

| scene (slot) | frames | reel time | what it does |
|---|---|---|---|
| `us_open` | 0-179 (180) | 0.0-6.0 | **HOOK.** "MOST TAX-SAVING MOVES EXPIRE ON" + a calendar flipping to **DEC 31**. In the silence: 11:59 PM, the second hand ticking. **4.8 drop:** "5 MOVES TO MAKE BEFORE MIDNIGHT". |
| `us_moves` | 180-719 (540) | 6.0-24.0 | **The 5 moves**, 3.6 s (6 beats) each, on the beat: 401(k) $24,500; harvest losses $3,000; give $1,000 / $2,000; Q4 estimate JAN 15; FBAR $10,000. |
| `us_brand` | 720-1007 (288) | 24.0-33.6 | **Deadline + TaxWise.** APRIL 15, 2027 (+ the IRA/HSA bonus). The TW shield: "TAXWISE HAS YOU COVERED" and a checklist. CTA "DM us “TAX”". In the silence everything is sucked into a point of light. |
| `us_end` | 1008-1157 (150) | 33.6-38.6 | **The logo** explodes out of that point on the drop. The lockup holds, with "Tag the friend who files last-minute." |

## The shared kit (in `design/`, linked into every slot: read these files)
- **`design/taxwise.css`:** brand tokens. Midnight navy, champagne gold, ivory, and the royal blue only as a
  rim or glow. Montserrat and Cormorant Garamond.
- **`design/why.css`:**
  - the layout grid and type classes: `.why-kicker` y 330, `.why-head` y 410, `.why-num` centred at y 880,
    `.why-label` y 1215, `.why-foot` y 1370;
  - `.why-gold`, the gold metal type.
- **`design/us-bg.js`:** **the shared background for THIS reel**, a pure function of reel time, re-timed to the
  100 BPM music: pulses on its downbeats, darker in the silences.
  - Call `usBG.mount(stage)` then `usBG.drive(tl, T0, DUR)`.
  - **Always use it, and never paint another full-frame background over it.**
- **`design/why-ring.js`:** the gold ring (centre (540, 880), r 300) with a gauge. It makes a good clock face:
  add 12 tick marks and two hands.
- **`design/tw-mark.js`:** the TaxWise TW shield as vector (`twMarkSVG`, `TW_PATHS.t/.w/.diamond`).
- **`slots/_us_template/`:** a working starter with all of the above wired. Start from a copy.

**Reference code from the finished "Why Singapore?" reel.** Copy and adapt freely, within your own slot:
- `slots/why_tax/` and `slots/why_start/`: number rolls, gauge, stopwatch, kicker style;
- `slots/why_global/`: globe;
- `slots/why_taxwise/`: TW mark assembling in a ring, glass checklist ticking on beats;
- `slots/why_end/`: CTA pill, the suck-in to a point, and the logo lockup exploding out of it.

They are proven designs. Reuse them, re-timed to this music.

## Look and quality bar
The same as the brand's last reel:
- **Premium finance with Gen-Z rhythm:**
  - every downbeat changes something, every clap lands something smaller;
  - expo/back eases, overshoot, short motion blur on fast moves;
  - masked type reveals, light sweeps on gold, numbers that roll;
  - gentle camera pushes, glows, particles.
- **Colour:** navy, gold metal, ivory. **No red, no flags, no other brands' logos, no emoji** (draw icons as
  inline SVG: a calendar, a clock, coins, a chart, a heart or hand, a globe or bank).
- **Readable:**
  - every line fully legible for **≥ 0.8 s**;
  - heads 64-80 px, big numbers 180-250 px, labels 36-46 px, footnotes 22-26 px;
  - anything that must be read in **y 300-1430, x 70-1010**.
  - The compositor draws a TaxWise watermark and a 5-segment progress bar at **y 255-312**, from 4.8 to
    24.0. Keep that band clear.
- **Copy:** use **exactly** the copy in your SPEC. It is fact-checked against IRS sources; don't add claims,
  numbers or services.

## Hard technical rules
1. **Canvas and duration:** 1080x1920, 30 fps, opaque (the shared background is the bottom layer).
   `data-duration` = frames / 30, so the render has exactly your frame count.
2. **Projects:** one HyperFrames project per scene: `cp -r slots/_us_template slots/<name>` (from
   `videos/taxwise-singapore/`), then edit `index.html` and `meta.json`.
   - No network.
   - Copy anything you need from other slots into your own slot.
3. **Deterministic only:**
   - one paused GSAP timeline on `window.__timelines["main"]`, with `tl.seek(0)` at the end;
   - timed elements get `class="clip"`, `data-start` and `data-duration`;
   - a seeded PRNG, no Math.random, Date.now or requestAnimationFrame;
   - per-frame drawing goes in an `onUpdate` of a tween on a proxy object.
   - Read `/home/user/Video_Claude/.claude/skills/hyperframes-core/SKILL.md` if you need the contract.
4. **CLI:** `npx --yes hyperframes@0.8.191 check`, then render under the shared lock, as ONE bash command with a
   20 min timeout:
   ```bash
   L=/tmp/claude-0/-home-user-Video-Claude/a453a68b-0178-511a-8cf8-a8069ad179ec/scratchpad/hf-render.lock
   until mkdir "$L" 2>/dev/null; do
     [ -n "$(find "$L" -maxdepth 0 -mmin +25 2>/dev/null)" ] && rmdir "$L"
     sleep 15
   done
   trap 'rmdir "$L" 2>/dev/null' EXIT
   rm -rf ./renders/png && npx --yes hyperframes@0.8.191 render . --format png-sequence -q high -o ./renders/png
   rmdir "$L"; trap - EXIT
   ```
   Then verify the frame count. Frame N (1-based) is at reel time T0 + (N-1)/30.
5. **TIME BUDGET: the client is waiting.**
   - Build, render, review ONE contact sheet (first and last frames, cue frames, every 0.5 s), fix real
     problems, re-render once if needed, and report.
   - **Aim to report within ~35 minutes.**
   - No polishing passes beyond that.
6. **Scope:** work only in your own slot folders. No git. Don't modify `design/`, the templates or other
   slots. Don't ask questions: choose the sensible reading and say so in your report.

## Your report (final message)
Per scene:
- the frame count;
- a **complete cue list in reel seconds**: every slam, pop, tick, roll (start/land), sweep, flip, whip,
  stamp, flash and transition, with a few words each. The sound designer places an effect on each.
- any copy you had to adjust, and why.

Keep it short.
