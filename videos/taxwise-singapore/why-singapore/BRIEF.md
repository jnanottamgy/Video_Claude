# Scene builders' brief: "Why Singapore?", a TaxWise Consultants reel

You are building animated scenes for a **40.0 s Instagram Reel** (1080x1920, 30 fps). It is fully graphical:
no footage, no presenter, no voice. Only motion graphics, kinetic type and the music (Metro Boomin's
"Superhero" instrumental: dark, heroic, cinematic trap). The client is **TaxWise Consultants**, a chartered
accountancy and finance firm from Bangalore and Chennai that has just opened in **Singapore**. This is a paid
campaign piece and has to look like a top motion-design studio made it.

The film's argument:
1. Where should you build your business in 2026?
2. Singapore is #1.
3. Here are five reasons (each a hard number).
4. TaxWise can set you up there.
5. Call to action, then the logo.

**One idea carries the whole film: THE RING.** A thin gold circle hands over from scene to scene and becomes
a different object in each one:
- a #1 medal, then a tax gauge, then 0%, then 100% ownership, then a stopwatch;
- then the globe, then a AAA seal, then the TaxWise shield.

That continuity is the "wow". Every cut is a match cut, and it reads as one unbroken shot.

## The film
Times are reel seconds. The music: 116.70 BPM, so one beat is 0.514 s and one bar is 2.057 s.
- Before 4.113 is the intro: no drums. It goes **completely silent at 3.599**.
- **4.113 is THE DROP:** the 808 slams in.
- From then on, a bar's downbeat (`*`, the 808) is the hard hit, and beat 3 (`§`, the snare) is the second
  hit.
- **36.503 is the stop:** the beat cuts to silence for one beat.
- **37.000 is the FINAL HIT**, which rings out to 40.0.

| scene (slot) | frames | reel time | what it does |
|---|---|---|---|
| `why_hook` | 0-122 | 0.000-4.100 | **HOOK.** "WHERE SHOULD YOU BUILD YOUR BUSINESS IN 2026?" Then an IMD 2026 countdown (#3 Switzerland, #2 Hong Kong, #1 = a letter scramble), which freezes in the silence. |
| `why_reveal` | 123-246 | 4.100-8.233 | **THE DROP: SINGAPORE.** #1 most competitive economy (IMD 2026), #1 freest economy (Heritage 2026), "5 reasons why". The #1 medal grows into THE RING. |
| `why_tax` | 247-369 | 8.233-12.333 | **01 Low tax.** The gauge fills to 17%, then drains to ~6.4% for startups, then on toward 0. |
| `why_zero` | 370-493 | 12.333-16.467 | **02 Keep what you earn.** 0% capital gains tax; 0% tax on dividends. |
| `why_start` | 494-616 | 16.467-20.567 | **03 Start fast.** The ring fills to 100% foreign ownership, then becomes a stopwatch: registration usually approved within 15 min. |
| `why_global` | 617-739 | 20.567-24.667 | **04 Go global.** The ring becomes a globe and arcs fire from Singapore: ~100 tax-treaty partners, 29 FTAs. |
| `why_aaa` | 740-863 | 24.667-28.800 | **05 Rock-solid.** The ring becomes a seal: AAA from S&P, Moody's (Aaa) and Fitch. |
| `why_taxwise` | 864-1048 | 28.800-34.967 | **TaxWise.** The ring becomes the TW shield. "READY TO SET UP IN SINGAPORE?" and a checklist of services ticking on the beat. |
| `why_end` | 1049-1199 | 34.967-40.000 | **CTA, then the logo.** "DM us SINGAPORE" / twchartered.com. Everything sucks in during the stop, then the logo lockup slams on the final hit and holds. |

Your SPEC has your scenes' exact copy, beats (global and local) and direction.

## The shared kit (in `design/`, linked into every slot: read these files)
- `design/taxwise.css`: brand tokens. Midnight navy, champagne gold, ivory, the brand's royal blue (only
  as a rim, a glow, one detail). The fonts are Montserrat 300-900 and Cormorant Garamond (incl. italics).
- `design/why.css`: the reel's layout grid and type:
  - `.why-kicker` (y 330), `.why-head` (y 410), `.why-num` (centred on the ring), `.why-label` (y 1215),
    `.why-foot` (y 1370);
  - `.why-gold` (gold metal type), `.why-stage`, `.why-layer`.
  - Use them so all nine scenes share one typographic system. You may restyle sizes within the ranges the
    file states.
- `design/why-bg.js`: **the shared background**, a pure function of reel time:
  - navy gradient, a royal-blue light pool behind the ring, drifting gold dust;
  - a light pulse on every downbeat after the drop.
  - Call `whyBG.mount(stage)` then `whyBG.drive(tl, T0, DUR)`, with T0 = your scene's global start
    (startFrame/30).
  - **Always use it and never paint another full-frame background over it.** It is what makes the cuts
    seamless. You may add scene elements on top: rays, a skyline, glows, particles.
- `design/why-ring.js`: **THE RING.** `whyRing.markup({id})` gives the stage-size SVG with:
  - `#<id>-thin`: the handoff ring;
  - `#<id>-thinglow`;
  - `#<id>-track`: the gauge's track, hidden;
  - `#<id>-arc` and `#<id>-glow`: the 16 px gold gauge, driven by `whyRing.setGauge(id, p)`, p 0..1 from
    12 o'clock clockwise.
  - Geometry: centre (540, 880), r 300.
- `design/tw-mark.js`: the TaxWise TW shield as vector. `twMarkSVG({fill, stroke, strokeWidth, cls})`, and
  `TW_PATHS.t / .w / .diamond` (three parts, viewBox 0 0 1000 1114.1) so it can assemble, draw on and
  shine.
- `slots/_why_template/`: a working starter scene with all of the above wired. Start from a copy of it
  (`cp -r slots/_why_template slots/<name>`). It renders a 4.1 s "17%" test.

**THE HANDOFF STATE.** It is the first frame of `why_tax`, `why_zero`*, `why_start`*, `why_global`,
`why_aaa` and `why_taxwise`, and the last frame of `why_reveal`, `why_start`, `why_global` and `why_aaa`.
It is exactly:
- the shared background;
- `whyRing.markup` with **only `-thin` and `-thinglow` visible** (opacity 1, as the markup ships);
- nothing else: no gauge, no text, no other elements.

(*) Within one builder, consecutive scenes may hand over in a richer state you design, as long as your two
frames match exactly. Builder B: tax → zero → start.

Match your handoff frames **exactly** (same SVG, same opacity, no scale or offset on the ring). The
compositor cuts hard between scenes and adds a flash or kick there.

## Look and quality bar
- **Studio-grade, cinematic, premium finance.** Think a top agency's launch film for a private bank, with
  Gen-Z rhythm:
  - every downbeat changes something;
  - every snare lands something smaller;
  - nothing sits still for more than ~1 s (slow drifts, parallax, a breathing glow, a camera push).
- **Motion:**
  - expo/power3/power4/back eases; never linear for arrivals;
  - staggered entrances; overshoot where things land;
  - fast moves get a short CSS blur (`filter: blur()`) that resolves to sharp;
  - masked reveals (type rising out of a line);
  - light sweeps across gold (`--tw-gold-sheen`, clipped to the type);
  - numbers that roll (tabular figures, with no width jitter);
  - 3D: a gentle `perspective` tilt on cards, a camera push or a pull.
- **Kinetic type:** Montserrat 800-900 for heads and numbers; tracked caps Montserrat 600-700 for labels.
  Cormorant Garamond italic is allowed for one elegant line per scene at most.
- **Colour:** navy ground, gold metal (`.why-gold`, never flat yellow), ivory type. Royal blue only as a
  glow or rim. **No red, no flags, no other brands' logos, no emoji** (draw icons as inline SVG).
- **Readability is law:**
  - every word must be fully legible for **at least 0.8 s**;
  - heads 64-80 px, big numbers 200-260 px, labels 38-46 px, footnotes 22-24 px (nothing smaller);
  - high contrast only.
- **Instagram safe zones:**
  - anything that must be read sits in **y 300-1430, x 70-1010** (the app's top bar, caption and button rail
    cover the rest);
  - decorative elements may go full-bleed.
  - y 260-312 is reserved: the compositor draws a progress bar there during the five reasons.
- **One idea per beat, landed hard.** Generous negative space. No clutter, no stock-template look, no flat
  boxes.
- **Copy:** use **exactly** the copy in your SPEC. Every number in this film is fact-checked against
  official sources. Do not add claims, numbers, superlatives or services.

## Hard technical rules
1. **Canvas and duration:**
   - The canvas is 1080x1920 at 30 fps. Scenes are **opaque**: the shared background is the bottom layer.
   - `data-duration` on `#stage` and `#scene` = your frames / 30 (your SPEC gives it to 6 decimals). The
     render must have **exactly** your frame count.
2. **One HyperFrames project per scene:**
   - Create it with `cp -r slots/_why_template slots/<name>` (from `videos/taxwise-singapore/`), then edit
     `slots/<name>/index.html` and `meta.json` (id/name).
   - CDNs are blocked: load nothing from the network.
   - If you need data or libraries from another slot (e.g. `slots/globe/lib/d3-geo.min.js`,
     `slots/globe/assets/globe-data.js`, `slots/hook_behind/assets/skyline.js`), **copy** them into your
     slot.
3. **HyperFrames rules.** Read `/home/user/Video_Claude/.claude/skills/hyperframes-core/SKILL.md` and
   `/home/user/Video_Claude/.claude/skills/hyperframes-animation/SKILL.md` first.
   - One paused GSAP timeline on `window.__timelines["main"]`, with `tl.seek(0)` at the end.
   - Timed elements get `class="clip"`, `data-start` and `data-duration`.
   - **Deterministic only:**
     - no Math.random, Date.now or requestAnimationFrame (use a seeded mulberry32);
     - per-frame drawing (canvas, the globe, scramble text) goes in an `onUpdate` of a tween on a proxy
       object, computed from the timeline's time alone.
   - Use `immediateRender: false` on later tweens of an already-tweened property.
4. **The CLI.** Always use the pinned CLI: `npx --yes hyperframes@0.8.191 ...` (it works here; it renders
   about 10-15 fps).
   - **check:** `npx --yes hyperframes@0.8.191 check`, then fix errors.
   - **render** under the shared lock, one project at a time (four builders share this 4-core machine), as
     ONE bash command with a 20 min timeout:
     ```bash
     L=/tmp/claude-0/-home-user-Video-Claude/a453a68b-0178-511a-8cf8-a8069ad179ec/scratchpad/hf-render.lock
     until mkdir "$L" 2>/dev/null; do
       [ -n "$(find "$L" -maxdepth 0 -mmin +25 2>/dev/null)" ] && rmdir "$L"   # stale (>25 min): take it
       sleep 15
     done
     trap 'rmdir "$L" 2>/dev/null' EXIT
     rm -rf ./renders/png && npx --yes hyperframes@0.8.191 render . --format png-sequence -q high -o ./renders/png
     rmdir "$L"; trap - EXIT
     ```
   - Verify the frame count (`ls renders/png | wc -l`). Frame N (1-based) is at reel time
     T0 + (N-1)/30.
5. **Look at your frames.** Make contact sheets with python/opencv in your own scratch folder:
   - your cue frames;
   - first and last frames;
   - a frame at every 0.25 s.
   Fix what's off: overlaps, clipped type, anything too small or too fast to read, handoff mismatches.
   **Iterate at least twice.** Judge it like a demanding creative director.
6. **Scope:**
   - Work ONLY inside your own slot directories.
   - Do not run git.
   - Do not modify `design/`, the templates or other slots.
7. Do not ask questions. Choose the most sensible reading, and say so in your report.

## Your report (final message)
For each scene:
- its frame count;
- its **cue list**: every slam, pop, tick, whoosh-worthy move, sweep, counter run (start/end), stamp, flash
  and transition, each with its **reel time** and a few words. The sound designer puts an effect on each,
  so be complete and exact.
- anything you couldn't do, and any copy you had to adjust (and why).

Keep it short.
