# Cinematic factory v1 — draft only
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
