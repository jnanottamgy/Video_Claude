#!/usr/bin/env bash
# One-time setup for Artem Novitckii's editing skills (vendor/claude-editing-skills, MIT).
#
# 1. GSAP from the npm registry into kit/vendor/. Upstream downloads it from cdnjs and jsdelivr,
#    which sandboxed sessions block; the npm registry is reachable. kit/vendor/ is gitignored.
# 2. The sample media at the pinned upstream commit: the showcase photographs, the demo clip
#    and its cutout, and the preview MP4s. They are fetched, never committed: six photographs are
#    Pinterest-sourced with no redistribution licence, and the demo clip is the author's own
#    footage (see assets/style-showcase/README.md). The five photographic styles render their
#    samples from them; your own images and footage replace them.
# 3. The kit's own setup: kit/.venv (groq, numpy, pillow, onnxruntime), a HyperFrames warm-up and
#    the RobustVideoMatting cutout model (GPL-3.0, downloaded, not committed).
#
# The six talking-head skills transcribe with Groq Whisper and need GROQ_API_KEY.
#   scripts/setup-editing-skills.sh
set -euo pipefail

REPO=https://github.com/artemnovitckii/claude-editing-skills.git
REF=beff6b868a8c1bdfad8661bd8a298497e75568a3   # the commit vendored in vendor/claude-editing-skills

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
pack="$root/vendor/claude-editing-skills"
kit="$pack/kit"

say() { printf '  %s\n' "$*"; }

# 1. GSAP: 3.12.5 for the six talking-head skills, 3.15.0 for the five photographic styles
mkdir -p "$kit/vendor"
gsap() {   # gsap <version> <destination>
  [ -s "$2" ] && { say "gsap $1 present"; return; }
  tmp=$(mktemp -d)
  (cd "$tmp" && npm pack --silent "gsap@$1" >/dev/null && tar xzf gsap-*.tgz package/dist/gsap.min.js)
  cp "$tmp/package/dist/gsap.min.js" "$2"
  rm -rf "$tmp"
  say "gsap $1 from npm"
}
gsap 3.12.5 "$kit/vendor/gsap.min.js"
gsap 3.15.0 "$kit/vendor/gsap-3.15.0.min.js"

# 2. Sample media at the pinned commit
if [ -s "$pack/assets/style-showcase/explainer.mp4" ]; then
  say "sample media present"
else
  cache="$root/vendor/.cache/claude-editing-skills"
  if [ "$(git -C "$cache" rev-parse -q --verify HEAD 2>/dev/null || true)" != "$REF" ]; then
    rm -rf "$cache"; mkdir -p "$cache"
    git -C "$cache" init -q
    git -C "$cache" remote add origin "$REPO"
    GIT_LFS_SKIP_SMUDGE=1 git -C "$cache" fetch -q --depth 1 origin "$REF"
    git -C "$cache" -c advice.detachedHead=false checkout -q --detach FETCH_HEAD
  fi
  for f in "$cache"/assets/style-showcase/*; do [ -e "$pack/assets/style-showcase/${f##*/}" ] || cp "$f" "$pack/assets/style-showcase/"; done
  mkdir -p "$pack/docs/style-showcase"
  for f in "$cache"/docs/style-showcase/*.mp4 "$cache"/docs/style-showcase/*.jpg; do [ -e "$pack/docs/style-showcase/${f##*/}" ] || cp "$f" "$pack/docs/style-showcase/"; done
  say "sample media fetched at ${REF:0:7}"
fi

# 3. The kit's setup (venv, packages, HyperFrames warm-up, cutout model)
bash "$kit/setup.sh" --cutout
