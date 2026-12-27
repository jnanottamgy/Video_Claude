# Video_Claude

An AI video-production workspace for Claude Code. **50 skills** from eight upstream
projects are installed and wired up, covering the whole pipeline: transcribe and
cut real footage, generate voiceover/music/imagery, compose in HTML or React, turn
talking-head clips into templated reels, clip long videos into shorts, plan hooks,
and render to MP4.

Open Claude Code in this directory and describe the video you want.

```bash
./setup.sh      # system deps (ffmpeg, python packages) — run once per machine/session
claude
```

## What's installed

| Source | Skills | What it does |
| --- | --- | --- |
| [browser-use/video-use](https://github.com/browser-use/video-use) | `video-use`, `manim-video` | **Edits real footage by conversation.** Drop raw takes in a folder, get `final.mp4`. Cuts filler words and dead air, colour grades, burns subtitles, keeps session memory in `project.md`. |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | `hyperframes` + 8 `hyperframes-*` / `media-use` | **Write HTML, render video.** Composition contract, GSAP/Lottie/Three.js animation, audio mixing, a ~400-item block registry, and an asset resolver. Start at `/hyperframes` — it routes to the rest and installs creation workflows on demand. |
| [remotion-dev/skills](https://github.com/remotion-dev/skills) | 14 × `remotion-*` | **Video as React.** Official Remotion skills — create, caption, animate, preview in Studio, render, upgrade, shared elements, licensing. `remotion-best-practices` is the router. Installed with `npx skills add remotion-dev/skills` (pinned in `skills-lock.json`). |
| [digitalsamba/claude-code-video-toolkit](https://github.com/digitalsamba/claude-code-video-toolkit) | `ffmpeg`, `elevenlabs`, `acestep`, `ideogram4`, `ltx2`, `qwen-edit`, `moviepy`, `runpod`, `playwright-recording`, `frontend-design`, `remotion` | **Generation + encoding.** AI voiceover, music, image and video generation on open-source models via your own GPU, plus raw FFmpeg and browser screen-recording. Also ships 14 slash commands (`/video`, `/setup`, `/brand`, …). |
| [blixvip/NullMotion](https://github.com/blixvip/NullMotion) | `nullmotion` | **26 ready-made motion templates + an ad-breakdown viewer.** Notification toasts, AI chat, prompt typing, CTAs, stat bars, HUD and more, each a HyperFrames composition: copy one, change the text, render. Fetched by `setup.sh`, never committed ([why](#about-null-motion)). |
| [artemnovitckii/claude-editing-skills](https://github.com/artemnovitckii/claude-editing-skills) | `trial-reels`, `behind-the-person`, `explainer`, `split-screen`, `ranking-list`, `storytelling`, `shape-shift`, `picture-stack`, `scene-switch`, `visual-notes`, `orbit-reel` | **Talking-head clips into templated 9:16 reels.** Six workflows anchor every visual to a spoken word: 3 trial-reel looks, graphics behind you, an explainer panel, a split screen, a tier list, story cards. Five photographic styles (orbiting cards, match cuts, scene switches) start from editable templates. Renders with HyperFrames; the six talking-head ones transcribe with Groq (`GROQ_API_KEY`). Code in `vendor/claude-editing-skills/` ([setup](#about-the-editing-skills)). |
| [louisedesadeleer/clipify](https://github.com/louisedesadeleer/clipify) | `clipify` | **Long video into social clips.** Finds funny moments (or every chop, hit or drumbeat), cuts them, reframes 16:9 to 9:16 following the speaker, and burns word-by-word captions. Local Whisper, no API. |
| [ootto-ai/claude-virality-skill](https://github.com/ootto-ai/claude-virality-skill) | `virality` | **Hooks, scripts and post-mortems for Reels/TikTok/Shorts.** An 8-point first-3-seconds checklist from 262 posts' winners and flops, a line-by-line script where every line has a visual, a comment keyword and a caption. |

Run `/hyperframes` for HTML-based motion graphics, `remotion-best-practices` for
React video, or just describe footage you want edited and `video-use` takes over.

### About OpenAI Whisper

[openai/whisper](https://github.com/openai/whisper) was also requested. It is **not a
skill** — it has no `SKILL.md` and nothing for an agent to load. It is a Python
speech-recognition library, so it is installed as one (`setup.sh` runs
`pip install openai-whisper`) and any skill can call it.

It matters here because `video-use` transcribes through **ElevenLabs Scribe, which
is a paid API**. Whisper is the free, local, offline alternative:

```bash
whisper take01.mp4 --model small --output_format srt
```

Use it to rough out a transcript at no cost; use Scribe when you need word-level
timestamps, speaker diarization and filler tagging, which is what `video-use`'s
cutting logic is built around.

### About the editing skills

[artemnovitckii/claude-editing-skills](https://github.com/artemnovitckii/claude-editing-skills) is
vendored at commit `beff6b8` in `vendor/claude-editing-skills/`. Each skill finds its shared `kit/`
through the real path of its folder, so `.agents/skills/<name>` links into `vendor/…/skills/<name>`,
the same layout upstream's own `install.sh` produces.

- **Committed:** the skills, the kit's Python and its fonts (MIT code, SIL OFL fonts).
- **Fetched by `scripts/setup-editing-skills.sh`** (run by `setup.sh`; all of it gitignored):
  - the kit's Python environment, `kit/.venv` (`groq`, `numpy`, `pillow`, `onnxruntime`);
  - GSAP, pulled from the npm registry because upstream's cdnjs/jsdelivr downloads are blocked in sandboxed sessions;
  - the RobustVideoMatting cutout model (GPL-3.0, downloaded, never committed);
  - the sample media: the showcase photographs, the demo clip and the preview MP4s.
- **Why the sample media is fetched, not committed:** six of the photographs are Pinterest-sourced with no
  redistribution licence, and the demo speaker is the author. Use them only to reproduce the samples;
  your own images and footage replace them (`assets/style-showcase/README.md`).
- **Keys:** the six talking-head skills transcribe with Groq Whisper, so they need `GROQ_API_KEY`
  (free). The five photographic styles need no key.
- **A harmless false alarm:** the kit's setup may say this ffmpeg has no `libvpx-vp9`. It does. The
  check pipes into `grep -q` under `pipefail` and misfires. Cutouts work.

### About the awesome list

[zhuyansen/awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills) was
also requested. It is **not a skill**: it is a curated directory of links to other people's video skills
(CC0), with no `SKILL.md` and nothing for Claude to load. Nothing from it is installed. Browse it, and
install any skill it lists the same way as the ones above.

### About Voice Studio (Keepvoice)

[voicestudiohq/voicestudio](https://github.com/voicestudiohq/voicestudio) was also requested. Its
README says the two skills in it (`keepvoice-cli`, `keepvoice-mcp`) are **for the old Voice Studio app
and don't work with Keepvoice**, the Mac app that replaced it. Both need the desktop app running on a
Mac with Apple silicon, so they can't run in this Linux workspace either. They are **not installed**.
Keepvoice now ships its own skill, command-line tool and MCP server: install the app on your Mac, then
open its Settings → Agents to connect Claude Code there.

### About Null Motion

[blixvip/NullMotion](https://github.com/blixvip/NullMotion) was also requested. Like Whisper,
it is **not a skill**: it is a local web app with no `SKILL.md`. Two parts of it are useful
here, so a small wrapper skill, `nullmotion`, explains them to Claude:

- **26 motion templates**, each a self-contained HyperFrames composition. The wrapper's
  `scripts/template.mjs` copies one out with its own GSAP, assets and the Inter font, ready
  to edit and render with `npx hyperframes render`.
- **The breakdown viewer**: a finished ad on top, black-and-white drafts for each section
  underneath, frame-synced, with MP4 export. Export needs Chrome or Edge on your own machine.

It is **fetched, not committed**. Upstream has no licence (all rights reserved) and ships
other creators' ads, and this repo is public. `setup.sh` runs `scripts/fetch-nullmotion.sh`,
which pulls the pinned 1.0.0 commit into the gitignored `vendor/nullmotion/`. For the same
reason, treat the templates as drafts and inspiration: ask the author before a template's
code or exact look goes into a published video.

## Layout

```
.agents/skills/     real skill directories (source of truth)
.claude/skills/     symlinks into the above — what Claude Code loads
.claude/commands/   14 slash commands from the toolkit
vendor/
  claude-code-video-toolkit/   toolkit checkout; its skills reference
                               tools/, lib/, templates/ at this root
  claude-editing-skills/       11 editing skills + their shared kit/ (MIT);
                               venv, GSAP, model and sample media fetched
  nullmotion/                  Null Motion app, fetched by setup.sh (gitignored)
scripts/            fetch-nullmotion.sh, setup-editing-skills.sh, vendor-cdn-deps.sh
setup.sh            installs ffmpeg + python packages, fetches Null Motion,
                    sets up the editing skills' kit
.env.example        API keys — copy to .env
```

Skills are **committed to this repo**, so a fresh clone or a new Claude Code web
session has them immediately with no network fetch. Only system dependencies need
`./setup.sh`. Two exceptions, both fetched by `./setup.sh`:
- the Null Motion app behind the `nullmotion` skill (see [About Null Motion](#about-null-motion));
- the editing skills' environment and sample media (see [About the editing skills](#about-the-editing-skills)).

## API keys

Copy `.env.example` to `.env` and fill in what you actually use. Only one key is
needed to get started:

- `ELEVENLABS_API_KEY` — transcription and voiceover. Required for `video-use`'s
  cutting workflow. ([get one](https://elevenlabs.io/app/settings/api-keys))

- `GROQ_API_KEY` — word-timed transcription for the six talking-head editing skills
  (`trial-reels`, `behind-the-person`, `explainer`, `split-screen`, `ranking-list`,
  `storytelling`). Free. ([get one](https://console.groq.com/keys))

Everything else (`RUNPOD_API_KEY`, `IDEOGRAM_API_KEY`, R2 storage) is optional and
only used by the toolkit's cloud-generation skills.

## Requirements

- **ffmpeg** — hard requirement, installed by `setup.sh`
- **Node.js 22+** — HyperFrames needs 22+, Remotion needs 18+
- **Python 3.10+** — for `video-use` helpers and whisper

## Restricted networks (Claude Code web sessions)

Sandboxed environments often block public CDNs. Two things break, both with fixes:

**HyperFrames renders fail** at the final correctness gate:

```
sub_timeline_script_failure: A sub-composition timeline script failed to load
  (https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js)
```

Scaffolds load GSAP from jsdelivr. The npm registry is usually still reachable, so
vendor it locally and re-render:

```bash
scripts/vendor-cdn-deps.sh path/to/project   # pulls the package from npm, rewrites the <script> tag
cd path/to/project && npx hyperframes render
```

**Whisper model weights:** `openai-whisper` downloads its models from
`openaipublic.azureedge.net` on first use. As of December 2026 that host is reachable from
this repo's Claude Code web sessions; the Hugging Face mirror is not. `whisper-ctranslate2`
fetches from Hugging Face, so `clipify` should use `openai-whisper` here. Where the download is
blocked, copy a `.pt` model into `~/.cache/whisper/` and Whisper works offline.

## Notes

- The toolkit's `remotion-official` skill is **not** wired into `.claude/skills`: it
  is a vendored snapshot of Remotion's own router (v4.0.522) that declares the same
  frontmatter name as the upstream `remotion-best-practices` (v4.0.525) installed
  from `remotion-dev/skills`. Two skills sharing one name breaks resolution, so the
  newer upstream copy wins. The files remain under
  `vendor/claude-code-video-toolkit/.claude/skills/remotion-official`.
- The toolkit checkout is trimmed of its `examples/`, `assets/`, `showcase/`,
  `docs/` and `tests/` directories (~19 MB of demo media). Its code — `tools/`,
  `lib/`, `scripts/`, `templates/`, `brands/` — is intact, which is what its skills
  reference. For the full upstream checkout, clone it separately.
- Upstream licences:
  - Apache-2.0: hyperframes.
  - MIT: video-use, the toolkit, whisper, claude-editing-skills (code and instructions), clipify, the virality skill.
  - CC0: the awesome list.
  - None: Null Motion, which is why it is fetched rather than committed.
  - Fonts: the Inter font bundled with the `nullmotion` skill, and the editing kit's fonts, are SIL OFL 1.1 (licences alongside them).
  - Not redistributed here: the editing skills' sample photographs and demo clip, whose rights are separate, and the RobustVideoMatting model (GPL-3.0).
