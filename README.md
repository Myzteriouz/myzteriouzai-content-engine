# myzteriouzai-content-engine

> **V7 precedence:** [Anime production director](./anime-production-director.md) and the V7 runbook supersede all older whiteboard, stock, static-pan, mandatory-nature, and two-gate defaults. Genre and production mode are independent. Three exact approval gates remain mandatory.

Private content engine for Instagram **@myzteriouzai** — AI agents explained simply. I teach you how to build AI agents & solutions.

## What is here
- `myzteriouzai-reels-engine.md` — **single source of truth** (retention-first format, Ankit 29 Dec 2026)
- `creative-metaphor-director.md` — nature-bridge skill: AI concept → natural system, runs after topic pick, before hook-and-script
- `voice-director.md` — voice skill: playful, classy, calm-confident delivery; voice pass after hook-and-script, before TTS/recording
- `human-realism-layer.md` — realism add-on for voice-director: micro-cues, anti-AI phrasing, room tone; runs with voice pass
- `human-video-layer.md` — human-like video add-on: tactile ink/paper visuals, real anchor, hybrid shooting blueprint; pairs with creative-metaphor-director + human-realism-layer, runs at render
- `skills/myzteriouzai-reels/SKILL.md` — agent skill: how to make each reel
- `INSTRUCTIONS.md` — rules, format, approval gate
- `config.optimised.json` — machine config
- `docs/TOPICS-50-AND-FIRST-FIVE-SCRIPTS.md` — 50 topics (Series 1–5), first five scripted
- `docs/PROFILE-PLAN-and-7-REELS.md` — profile plan
- `renderer/render_first_five.py` — local 1080×1920 renderer (drafts)

## Planned stack (not yet run — review before executing external code)
1. Hooks/scripts: instagram-agent-skill (draft-only)
2. Daily render: local whiteboard dark-canvas diagram, 65–75 words, 22–28s, voice 1.05–1.12x per voice-director, synced captions+SFX — stock footage deprecated (see engine file)
3. Hero visuals: Pixelle-Video/ComfyUI only with GPU/API budget approval

## Rules
Draft only. Exact video + caption approval before any post. No AI Test Scorecard. No client names. No paper claims. AI disclosure. Licensed audio via Instagram picker only. CTA: save/comment-keyword; ankitmistri.com bio/pinned only. No guaranteed-viral claims.

Videos/media are not stored here (large binaries stay local).

## Cinematic factory v1
- `factory/README.md`: setup, rendering, testing and approval flow.
- `factory/episode.json`: first ant-colony reel, timed captions and technical claims.
- `renderer/cinematic_reel.py`: animated 9:16 motion graphics with generated plates and narration.
- `factory/pipeline.py`: validation, SHA-256-bound draft review, and metrics.
- `world/index.html`: interactive perspective-projected agent coordination simulation.
- `tests/test_factory.py`: approval and validation tests.

This version is still draft-only. Media and credentials remain outside the repo. The initial reel is 2.5D, while the world is an independent interactive model, not photorealistic animation. No new auto-post capability.

## Mandatory orchestration v2 (current)
The first two seconds are a near-black cold open with a readable hook and an emerging image, not blank silence. For every publishable draft, use `factory.orchestrate`: hash the creative direction inputs and episode plan, require Gate 1 approval, require human listening review of the actual voice asset (own recording or directed synthetic; never offline robotic fallback), render with embedded narration, decode and validate the exact file, then require Gate 2 approval of the exact video and caption. No automated posting. Human review cannot be replaced by loudness measurements or a generated voice flag. `factory/README.md` has the current runbook. Earlier static or draft-only workflows are legacy previews, not publishable outputs.


## Cinematic factory v3 — daily draft orchestration
Use `python -m factory.daily trends` for grounded topic discovery, `python -m factory.daily draft` to run five configured creative agents, and `python -m factory.daily metrics` for actual per-post feedback. The renderer accepts configurable technical graphs and overlays; all generation handoffs are draft-only. See `factory/README.md` for provider setup, commands and limitations. The v2 approval gates remain mandatory; no automatic posting or fabricated approval. External generation, analytics retrieval, and scheduling require an authorized host.


## Mandatory v4 approval gates (current, supersedes older gate names)
1. Gate 1: approve exact topic, claims, script, voice direction and educational caption plan.
2. Produce only static images. Generate a per-beat storyboard with `python -m factory.orchestrate storyboard` and show each exact script line beside the actual still image, including dark hook and architecture payoff. Include the complete Instagram caption: deeper technical explanation, example, caveat, takeaway, CTA, AI disclosure, and source URLs where applicable. Gate 2: Ankit explicitly approves the exact storyboard and caption. No voice/video production or animated previews before this approval.
3. Generate human-directed voice, obtain actual listening review, then use `factory.orchestrate build` with both approval hashes. Gate 3: Ankit approves exact final video and caption before any separately authorized publication. Any edit invalidates relevant approval. No auto-post or self-approval. See `factory/README.md` for commands.


## v5 cinematic world team (current)
Nature is optional. Select direct technical, realistic physical action, imagined 2090, cosmic, mythic/fantasy or surreal worlds based on mechanism fit. See `creative-world-team.md` and `factory/README.md`. Each narrative beat needs an actual still, independent subject motion, explicit technical mapping, and continuity/alignment review. Gate 2 approves static storyboard before motion/narration; no still-pan fallback in production. `factory.animate` supports original artist-prepared Blender scenes and keyframes; `factory.motion` validates actual clips, and the renderer composites them with embedded speech. Adult male medium-low warm soothing voice at 1.10–1.15x natural conversational pace; actual human listening reviews required. All three approvals remain mandatory. No auto-post.


## v5.1 — Animation art direction anthology
Eleven original style presets are integrated independently of world selection, including dreamy anime, intimate character art, noir, epic atmosphere, tactile miniature motion and painterly 3D. See `animation-style-director.md` and `factory/styles.py`. Story-relevant transitions only; reference art, characters and music are not copied. Actual subject motion and approvals remain mandatory.


## v6 — Mystery and Imagination Studio
29 genres, 27 original mystery premises, and distinct fiction/documented mystery/technical execution routes. Fiction does not require invented evidence or a technical diagram; label imagined content, maintain factual boundaries, motion, reflective caption, and all three approval gates. See `mystery-story-director.md`, `factory/genres.py`, `factory/README.md`.

## V7 — Anime Production Engine
Four production modes: 2D anime, 3D cel-shaded anime, hybrid anime (fiction default)
and cinematic realism. New daily drafts have a character bible and per-beat acting,
framing, camera, lighting and effects direction. Original prepared Blender scenes
can animate bones, facial shape keys, camera optics and lighting with optional
toon materials. Authorized external animation/artist clips are also accepted
after Gate 2. The compositor uses planned transitions rather than generic
particles. Seven human shot-quality criteria plus automated motion and audio
diagnostics are required; no auto-post. See [V7 runbook](factory/README.md) and
[production direction](anime-production-director.md). This is a production
pipeline, not a pretrained text-to-anime video model.

Validation: `python -m unittest discover -s tests -v`; optional local Blender
4.3 smoke test: `blender -b -t 2 --python-exit-code 1 --python tests/blender_smoke.py`.

## V7.1 zero-cost optional execution
See [the free-compute runbook](zero_cost/README.md) for hash-bound LTX-Video jobs, private Kaggle notebook, local reference-conditioned Chatterbox Nano narration, and review-only FFmpeg assembly. Free GPU availability is not guaranteed; no paid fallback.

## V8 — local zero-cost rendering (optional)
See [V8 local production runbook](v8/README.md) for CPU 2D, Blender CPU 3D,
Godot and Three.js adapters, local voice reference workflow, hardware routing
and exact scene approval. V7.1 optional CUDA inference and all three approval gates
remain unchanged. No automatic publication or spending.
