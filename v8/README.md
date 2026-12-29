# V8 Zero-Cost Production Engine — local, review-only

V8 extends V7.1; it does not overwrite previously approved plans, remove the existing
three gates, promise free cloud GPUs, or automatically publish. No paid API, API key,
credit purchase, external inference service, or automatic model download is needed for
the procedural engines. Local compute, electricity, disk and optional initial installation
are still required. Use commercially permitted original assets and, where applicable,
check upstream model and asset licenses before use.

## Review of V7.1
Existing V7 uses a prepared Blender scene or provider/artist motion. V7.1's LTX runner
requires a suitable CUDA GPU (and Kaggle is quota-dependent). V8 adds local frame
rendering, an explicit hardware recommendation, offline reference-conditioned narration
handoff, and review receipts that never assign themselves a human pass. Existing V7
orchestrator, motion checks, caption review and final approval remain authoritative.

## Install and run on a low-end Windows laptop
Install Python 3.10+ and FFmpeg/ffprobe on PATH. From repository root:
```powershell
python -m pip install -r requirements.txt
python -m v8.engine doctor
python -m v8.engine smoke --engine flat2d --out private/test-2d.mp4
python -m v8.engine smoke --engine flat2d --full --out private/test-2d-full.mp4
```
The Intel i3-6006U / 8 GB / HD 520 profile routes to CPU 2D; 3D requested explicitly
routes to Blender if installed, with CPU Cycles and two render threads. No NVIDIA GPU
is required. Start at 180x320 / 12 fps, then 360x640 / 24 fps. FFmpeg normalizes
to portrait 30 fps. The existing compositor builds 1080x1920; upscaling doesn't create
native high-resolution detail. Laptop-specific speed and compatibility are unmeasured.

Optional renderers:
- Blender 4.x CLI on PATH: `python -m v8.engine smoke --engine blender --out private/test-3d.mp4`.
  CPU Cycles renders independent 3D objects, limbs, and portal geometry.
- Godot 4 CLI named `godot` on PATH, running with a real graphics desktop and compatibility
  renderer: `python -m v8.engine smoke --engine godot --out private/test-godot.mp4`.
  Native movie mode; the engine refuses to pretend headless/dummy frames are a render.
- Node 22+, local Three.js and Playwright: `cd v8; npm install; npx playwright install chromium`;
  return to repository root, run `python -m v8.engine smoke --engine three --out private/test-three.mp4`.
  Set V8_CHROMIUM to a compatible already-installed Chromium executable if desired.
  The capture uses only local files, blocking other browser requests.
- Optional open-weight AI video: retain the pinned `zero_cost.prepare` and
  `zero_cost.ltx_runner` path in [V7.1](../zero_cost/README.md). Explicitly select
  suitable already-owned/free CUDA resources; no fallback to a paid API. The doctor
  reports a candidate at >=11 GiB NVIDIA memory, not compatibility certification;
  the actual runner checks GPU architecture, memory, source revision and job hashes.
  No automatic quota-limited cloud service. Do not send private references to public datasets.

The included portal-explorer recipe is an original, deliberately simple reusable test
asset with three palettes, animated limbs and independent portal motion. It is not a
general generative scene creator and not a reconstruction of Mystery 001's approved
storyboard. Extend the scene/worker with original story-specific designs and get exact
approval before using it for a production shot. No automatic substitution of styles
or characters on hardware failure.

## Production and approval
1. Existing Gate 1 plan and Gate 2 storyboard approvals via `factory.orchestrate`.
   Plan the local Blender route as `blender`; plan Godot/Three/2D as `artist_animation`.
   LTX uses existing V7.1 handoff and must have explicit route approval.
2. Write a local scene spec JSON, e.g.:
   ```json
   {"template":"portal_explorer","palette":"cyan","action":"approach_reveal","duration":3,"width":360,"height":640,"fps":24}
   ```
   Duration must match the beat. Show original scene design/still/motion direction to
   Ankit. Generate the scene receipt without rendering:
   ```text
   python -m v8.engine shot --episode private/episode.json --plates private/stills --storyboard-dir private/storyboard --gate1 PLAN_SHA --gate2 STORY_SHA --beat 1 --engine flat2d --spec private/spec.json
   ```
   Obtain explicit approval of this exact scene receipt and storyboard. The same command
   with `--scene-approval SCENE_SHA --out private/beat-01.mp4` renders. Changes to worker,
   palette, settings, beat, route, plan or storyboard invalidate the scene hash.
   Hashes bind artifacts but are not digital signatures: the operator must record real
   user approval, not self-approve. Rendering fails closed; to change engines, obtain
   a new scene approval (and re-plan if the existing route changes).
3. Human reviews subject motion, style, alignment and all seven V7 quality checks.
   The receipt starts pending. Compile rows into the existing motion manifest after
   actual review, retaining video and scene receipt hashes.
4. Narration: install the V7.1 pinned Chatterbox Nano environment and model weights once.
   Keep original authorized voice reference private. Example:
   ```text
   python -m v8.engine narrate --episode private/episode.json --plates private/stills --storyboard-dir private/storyboard --gate1 PLAN_SHA --gate2 STORY_SHA --reference private/reference.m4a --source PATH_TO_PINNED_CHATTERBOX --python PATH_TO_PYTHON311 --reference-consent yes --out private/narration.wav
   ```
   Offline cache required; missing weights fail, no generic fallback. Voice receipt
   contains exact plan, storyboard, sample and audio hashes; human listening, timing
   and casting review remain pending. No voice cloning from frequency-only metadata.
5. Use existing `factory.orchestrate build` with reviewed voice/motion manifests.
   Existing FFmpeg compositor checks resolution, duration, audio and decoding.
   Gate 3 requires explicit approval of exact final video + caption; no automated posting.
   V8 smoke videos are never eligible for publishing.

## Validation
`python -m unittest discover -s tests -v`.
Smoke tests intentionally use an original 1-second scene and no narration/music.
The test uses the existing motion sampling check and verifies decode; those checks
are not proof of story alignment, aesthetic quality, or manual review.
