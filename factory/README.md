# Cinematic factory v1 — draft only

> **V7 precedence:** [Anime production director](../anime-production-director.md) and the V7 runbook supersede all older whiteboard, stock, static-pan, mandatory-nature, and two-gate defaults. Genre and production mode are independent. Three exact approval gates remain mandatory.
The first episode uses three original AI-generated visual plates, kinetic composition, timed synthetic narration and an animated technical overlay. This is a 2.5D cinematic reel, not photorealistic 3D character animation. The interactive world in world/index.html is a separate lightweight, perspective-projected simulation.

## Run
- Python 3.10+, Pillow, NumPy and FFmpeg (ffprobe); DejaVu fonts.
- Generate three portrait plates in a single landscape 3:2 triptych: ant-level forest macro, overhead trail, underground chambers. No words or logos. Generate a 28-second dry narration using the episode beats; supply the WAV locally.
- python renderer/cinematic_reel.py --plates assets/ant-triptych.png --voice assets/narration.wav --output drafts/ant.mp4
- python -m factory.pipeline factory/episode.json --video drafts/ant.mp4 --out drafts/review.json
- python -m unittest discover -s tests -v
- Open world/index.html directly in a modern browser.
- Human reviews exact MP4 and caption. Approval is bound to their hashes; edits invalidate it. No automatic posting code, credentials, or uploads are included. Use the authorized Instagram integration only after exact approval.
- Record actual reach, saves, shares and average watch time; metrics() reports ratios. Compare against comparable episodes, not guaranteed thresholds. This v1 does not have live trend collection, automatic analytics ingestion, generative video, or a production scheduler.

Source assets and generated media stay local/private as in the existing repository policy. The public code contains no credentials or account tokens.

## Orchestration v2 — historical (superseded by v4)
The supported production entry point is now `python -m factory.orchestrate`.
1. Create an episode with the topic, claims, visual plan and narration beats; it must specify the human-realism and voice director layers and the dark two-second hook.
2. Run `python -m factory.orchestrate plan factory/episode.json --out drafts/plan.json`. Ankit reviews the exact plan and its hash (Gate 1).
3. Generate original visual plates and a directed narration (own recording preferred; synthetic voice must be human-reviewed). The offline Flite fallback is only for diagnostics, not for approval or publication. Have a human listen to the full original audio and complete a voice manifest with plan_sha256, voice_sha256, source (own_recording or directed_synthetic), human_listening_review (pass), and reviewer. Never fabricate the review.
4. Run `python -m factory.orchestrate build factory/episode.json --plates assets/ant-triptych.png --voice assets/narration.wav --voice-manifest drafts/voice.json --gate1 APPROVED_PLAN_SHA256 --out drafts/ant.mp4`. It checks input hashes, renders, decodes the output and prepares a review packet. An exact voice and video listening check is still mandatory.
5. Gate 2: Ankit approves the exact final video plus caption, not merely the topic. There is **no publishing API or unattended posting in this repo**. A verified application must capture the actual user approval; a hash is not proof of identity.
6. Track real metrics manually, compare against account-specific baselines. Generation providers, trend collection, account analytics ingestion, scheduling, and photorealistic 3D animation remain integration work.

The CLI coordinates existing assets and gates; it doesn't autonomously invoke the markdown creative agents. First-draft generation can be previewed outside the gated CLI but such a draft is not eligible for a publishing handoff.

## Orchestration v3 — trend intelligence, creative agents, generation handoffs
- `python -m factory.daily trends --config factory/trends.config.example.json --out drafts/YYYY-MM-DD/trends.json` collects configurable allowlisted RSS/Atom feeds, extracts grounded evidence and ranks recent relevant topics. Use `--fixture` for offline tests.
- Configure your own local/OpenAI-compatible model gateway via environment variables `CONTENT_MODEL_BASE_URL`, `CONTENT_MODEL_NAME` and optionally `CONTENT_MODEL_API_KEY`. For local Ollama use the OpenAI-compatible interface only after confirming your installation and available model. Never commit keys. No model calls occur without explicit configuration.
- `python -m factory.daily draft --trends drafts/YYYY-MM-DD/trends.json --out-dir drafts/YYYY-MM-DD/queue --limit 5` invokes five structured creative passes in sequence (research, metaphor, script, human voice, scene), checks their contracts, creates a hash-bound plan, episode and image/narration requests. All generated work is draft-only. Claims still need independent human verification; source snippets do not prove a factual claim.
- The host must execute generation requests through its authorized image and speech tools. Those connector credentials do not exist in this repository. The artifact receipt function hashes returned assets; it cannot claim listening approval. Follow the v4 gates below.
- `python -m factory.daily metrics --db private/feedback.sqlite --input private/metrics.json --out drafts/feedback.json` ingests actual per-post snapshots. Records need post_id, observed_at (ISO UTC), format, reach, shares, saves, avg_watch (seconds or null), duration (seconds). Latest snapshot wins. Missing watch time remains unknown; no invented baseline. Only compare formats after enough distinct posts.
- Scheduling is an external host responsibility: use ChatGPT automation or a trusted local scheduler to run the daily draft workflow. No cron is installed, no credentials are stored, and no posting API is called automatically. An eligible connector may fetch analytics, and publishing requires exact user approval.

The creative provider is intentionally opt-in. The default test suite uses a mock provider and feed fixture; real feeds and real LLM gateway depend on network/configuration. Current motion graphics remain 2.5D, separate from the interactive world.


## Orchestration v4 — script + actual images + educational caption approval (mandatory)
1. Gate 1: approve the exact topic, claims, timed script, rich Instagram caption and creative plan (plan_sha256). No video production yet.
2. Generate only the original still image plates. Run `python -m factory.orchestrate storyboard factory/episode.json --plates assets/ant-triptych.png --gate1 APPROVED_PLAN_SHA256 --out drafts/storyboard`. This creates a PNG preview for every script beat, including the dark hook and architectural reveal, and storyboard.json containing the exact spoken line, timing, frame filename/hash and full Instagram caption. Present the actual images beside their script lines.
3. Gate 2: Ankit approves the still images, script-image pairing and educational Instagram caption together (storyboard_sha256). Reject/revise as required. Do not generate video or voice before this approval; not even an animated preview. If a script, caption, source image, storyboard frame or renderer changes, obtain a fresh corresponding approval. Hashes identify exact assets, not user identity; never self-approve.
4. The Instagram caption adds meaningful detail beyond narration: hook, How it works, Example, Keep in mind, Takeaway, CTA, AI disclosure and source URLs where applicable. Minimum 100 words, maximum 2200 characters, up to five hashtags. Human factual review is mandatory; structural checks cannot establish truth.
5. Generate the directed voice and obtain real human listening approval. Then run `python -m factory.orchestrate build factory/episode.json --plates assets/ant-triptych.png --voice assets/narration.wav --voice-manifest drafts/voice.json --gate1 APPROVED_PLAN_SHA256 --storyboard-dir drafts/storyboard --gate2 APPROVED_STORYBOARD_SHA256 --out drafts/ant.mp4`. The gated build refuses missing or stale storyboard approval before invoking the renderer. The old raw renderer CLI is an internal utility only, not an alternate route around approval.
6. Gate 3: approve the exact final MP4 with embedded narration and exact educational caption. No automated publishing. All previously prepared review packets without a storyboard fingerprint are ineligible for publishing; regenerate the storyboard and get explicit approvals.

## v5 — cinematic world and actual subject movement (current)
The eight creative passes are research, world architect, metaphor/direct demonstration, script/caption, human voice, scene direction, motion choreography and technical-visual continuity review. See creative-world-team.md. All new work requires per-beat motion and an alignment review. The 2090, cosmic, mythic, surreal, direct-tech and ordinary physical worlds are supported alongside nature. Imagined 2090 and fictional analogies must be explicitly labeled on screen and in the caption. 
- Gate 1: approve the plan, which includes each narration line, shot's subject action and technical mapping, setting, continuity, camera, lighting, caption, and voice casting.
- Generate only the actual separate portrait PNG reference for each non-diagram beat, named beat-01.png, beat-02.png, etc. in a private folder. Use `python -m factory.orchestrate storyboard EPISODE --plates STILL_DIR --gate1 APPROVED_PLAN --out STORYBOARD_DIR`. Present images with line, motion direction, technical link and caption for Gate 2. The triptych is legacy; no legacy still-pan production exports.
- After Gate 2 only, use `python -m factory.orchestrate motion-requests EPISODE --plates STILL_DIR --gate1 APPROVED_PLAN --storyboard-dir STORYBOARD_DIR --gate2 APPROVED_STORYBOARD --out REQUESTS.json`. A trusted host must create the actual clips via an authorized provider or original local animation. No provider subscription is silently purchased. 
- Local Blender option: a production artist prepares an original .blend scene consistent with the approved still, with camera, lights, materials and named models/rigged parts. Write keyframes JSON: storyboard_sha256, beat, duration, tracks: [{object, keys:[{time,location:[x,y,z],rotation_euler:[rx,ry,rz],scale:[x,y,z]}]}]. Angles are radians; only fields being animated need be present. `python -m factory.animate EPISODE --plates STILL_DIR --gate1 APPROVED_PLAN --storyboard-dir STORYBOARD_DIR --gate2 APPROVED_STORYBOARD --beat 1 --blend ORIGINAL.blend --keyframes KEYS.json --out CLIP.mp4`. This renders actual independently transformed 3D objects, not a still image. It does not generate models, rigging, or photoreal assets automatically.
- Motion manifest: plan_sha256, storyboard_sha256, human_motion_review (pass only after actual human review), reviewer, clips array sorted by beat with beat, path, sha256, subject_motion_review and technical_alignment_review (pass only after actual human viewing). FFprobe checks portrait aspect and duration; frame samples reject obvious static clips but cannot verify semantic motion. Human review must verify action and continuity.
- Narration defaults to warm, soothing adult masculine medium-low/baritone-like timbre with a slightly brisk 1.10–1.15x pace, roughly 155–175 wpm where natural. After Gate 2 audition takes and obtain human listening review; manifest must include exact voice_profile and casting_listening_review (pass). Voice remains fully embedded in final video.
- Final build: same v4 command with STILL_DIR instead of triptych and additional `--motion-manifest MOTION.json`. Gated build requires actual motion clips for every narrative beat; the final technical diagram is animated by the existing compositor. Gate 3 exact MP4 + caption still mandatory.
- Unit tests use mock agents and static test stills. A real production run requires approved images, original/authorized 3D or video assets, actual reviewed speech and configured model/host. No photorealistic 3D footage or voice was generated by this code upgrade.


## v5.1 original animation style anthology
See animation-style-director.md and factory/styles.py. Art style is separate from the story world. Nine original stylized options plus documentary realism and technical illustration are integrated into the creative agent chain, per-beat reference prompts, storyboard and motion requests. One style per reel by default; up to three with explicit narrative justification and planned transitions (cuts, match cuts, motivated color reveals, dissolves). All stills and clips must use declared original designs, with no copied reference frames, characters or music. Gate 2 includes the selected artwork and style continuity; motion manifest now also requires style_continuity_review: pass for each actual reviewed clip. Presets are creative directions, not pretrained animation generators or automated material conversions. Rendering depends on an authorized original clip/artist-prepared Blender scene. Do not misrepresent this as automatic anime generation.


## v6 — Mystery and Imagination Studio
The 29 independent genre choices and seed queue are in factory/genres.py. Fictional microfilms, documented mysteries and technical explainers have different validation paths. Fiction is not forced to use AI news, citations, nature, or a diagram. It needs a fictional premise, genre, thought-provoking question, original story ending, consistent fictional label and reflective caption. Documented mysteries require evidence and a reconstruction label; no invented claims or certainty. Use `python -m factory.daily mysteries --history drafts --limit 5 --out drafts/MYSTERIES.json` then the existing daily draft command with --trends pointing to that file and a configured model gateway. Gate 1 storyboard plan, Gate 2 exact still/script/caption, Gate 3 exact MP4/caption remain mandatory. Read mystery-story-director.md. No automatic publishing.

## V7 — Anime Production Engine (current)
Pick animation mode before planning (ask the user when ambiguous):
`python -m factory.daily draft --trends TOPICS.json --out-dir drafts/QUEUE --production-mode hybrid_anime`.
Choices: `anime_2d`, `anime_3d`, `hybrid_anime`, `cinematic_realism`. If omitted: hybrid
for fiction, realism otherwise. New daily drafts run a dedicated structured production
director. Old v6 plans can be read for reference but cannot be built; re-plan and reapprove.
The original art preset, genre and production technique remain separate.

Gate 1 binds the script, cast bible, production mode, shot action, route, acting,
expressions, framing, lens, lighting, environment/VFX, transitions and code hashes.
Generate actual stills and show script and production direction for Gate 2. No motion
or voice production before explicit approval. After Gate 2 the motion requests
include mode, cast, route and shot directions. The authorized host or artist produces
actual clips; no provider is invoked automatically. A local artist may use a trusted
original .blend containing prepared meshes, rig/weights, shape keys, camera, lights,
materials and environments. No automatic model, drawing, rig, outline or environment
generation is promised. All four modes may use prepared Blender assets or externally
animated clips; 2D may use layered flat rigs, hybrid may use painted character planes,
3D anime may use cel materials, realism retains existing realistic materials.

For the gated Blender command in v5, use a V7 keyframe spec containing
`production_mode`, `storyboard_sha256`, `beat`, `duration`, and `tracks`.
Each track specifies kind, object, optional target (bone/shape key), interpolation
(BEZIER/LINEAR/CONSTANT), and ordered keys. Examples (adapt names and time to
the actual approved shot):
```json
{
  "production_mode": "anime_3d",
  "storyboard_sha256": "<approved exact storyboard hash>",
  "beat": 1,
  "duration": 3,
  "tracks": [
    {"kind":"bone","object":"TravelerRig","target":"forearm.L","keys":[{"time":0,"rotation_euler":[0,0,0]},{"time":2,"rotation_euler":[0,0.7,0]}]},
    {"kind":"shape_key","object":"Face","target":"Blink","keys":[{"time":0,"value":0},{"time":1,"value":1},{"time":1.2,"value":0}]},
    {"kind":"camera","object":"Camera","keys":[{"time":0,"lens":35},{"time":3,"lens":50}]}
  ],
  "toon_materials":[{"name":"Coat","colors":[[0.06,0.1,0.2],[0.2,0.4,0.6],[0.7,0.8,0.9]]}]
}
```
Object/bone channels: location, rotation_euler in radians, scale. Shape key:
value 0–1. Camera: location, rotation_euler, lens in mm. Light: location,
rotation_euler, energy. Toon conversion is opt-in (Eevee, not realism); outlines
and deformation quality depend on the prepared scene. Character shots require
changing bone/shape-key tracks, camera/light-only tracks fail. The artist must
inspect the actual motion and ensure the rig affects the visible character.

For each clip receipt after actual human viewing, add the manifest keys from v5
plus `production_mode`, planned `route`, `producer`, specific `quality_notes`
and `quality_reviews` with explicit pass/reject for acting, identity, style,
cinematography, continuity, artifacts and story_alignment. These are human
review assertions, not automated approvals. Automated video samples catch obvious
static clips; the final build also decodes and measures input and embedded audio
to reject missing/near-silent or prematurely ended narration. The cinematic
compositor drops generic repeated motes, headings and progress bars for V7;
dissolve and color reveal are implemented at beat boundaries, cut/match cut are
hard cuts (visual matching comes from asset direction). All actual clips still
need human review. Gate 3 approves the exact MP4 and caption; never auto-post.
