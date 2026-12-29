# V8.2 — fail-closed shot QA and review-only assembly

This layer addresses a real workflow failure mode: a decodable clip with
considerable pixel change may still be visually corrupted, too short, or
unbound to the approved motion job. The synthetic tests contain no actual
episode/voice material. Never infer visual quality, reviewer identity, or
final publishing approval from a digest or motion metric.

## Stage 1: one beat only

Use the existing private V7.1 job packet, unchanged prompt, conditioning
image, seed, shot duration and approved generation route. Confirm the exact
underlying creative approval, select an authorized free CUDA runtime, and
use the pinned upstream runner (Ampere or newer and sufficient free VRAM).
Keep all real inputs and outputs private. If the runtime, source revision,
or free quota is uncertain, pause. Run a single beat with the existing
`--beat 1` option. Do not normalize a shortened video by padding, looping,
or duplicating stills. Do not start subsequent beats until the first
candidate is visually accepted. A preview with a different configuration
is experimental, never production evidence. Changing the provider, source
creative material, route, or approved direction requires external approval.

## Stage 2: gate the clip

From the repo root, with the existing hash-bound V8.2 direction and approved
private jobs:

```sh
python -m v82.motion_gate --direction PRIVATE/direction.json \
  --jobs-dir PRIVATE/gpu-input --beat 1 --clip PRIVATE/clip.mp4 \
  --receipt PRIVATE/clip.json --out PRIVATE/gate.json
```

Exit 3 is a fail-closed outcome (blocked or visual review required).
Only `assembly_review_only` returns success. Check the JSON blockers and
warnings rather than treating decoding, motion, or exit status as creative
approval. It verifies exact video and job/plan/review hashes, pinned source
revision, zero-cost and publication policy, duration, normalized output
format, full decoding and explicit prior rejections. Unexpected chroma
drift and near-static samples are warnings, not identity detectors. Their
thresholds are exploratory and have not been broadly calibrated. Legitimate
motion, color or effects may trigger warnings, and corrupted clips may
escape them. A recorded rejection always blocks the exact clip.

When an actual external reviewer has reviewed the exact video, record
the review using the following fields, with actual values, never fabricated:

- `beat`, `video_sha256`, `direction_sha256`, `job_sha256`
- `decision`: `accept_for_review_only` or `reject`
- `reviewer`: actual reviewer identifier (never inferred by software)
- `checks`: each of acting, identity, style, cinematography, continuity,
  artifacts, story_alignment, independent_subject_motion
- `warnings_acknowledged`: exact list from this gate's warning output
- `evidence`: actual visual observations supporting the decision.

Use `--visual-review PRIVATE/beat-01.visual-review.json` and a new output
file. The gate validates the structure and hashes of that review; it
does not authenticate the reviewer. Only externally obtained genuine review
records should be supplied. Repeat separately on each subsequent beat.
No automatic accept or publishing.

## Stage 3: guarded assembly

Use the V8.2 wrapper (not the older direct draft assembly command):

```sh
python -m v82.assemble --direction PRIVATE/direction.json \
  --episode PRIVATE/review/episode.json --jobs PRIVATE/gpu-input/jobs.json \
  --clips PRIVATE/clips --reviews PRIVATE/visual-reviews \
  --voice PRIVATE/narration.wav --plates PRIVATE/review/stills \
  --out PRIVATE/draft.mp4
```

The wrapper rechecks actual bytes and requires all shot reviews to be
bound, complete, and accepted before invoking the pre-existing review-only
assembler and its narration/timing checks. The final cut and caption still
require exact final publishing approval. This is separate from the older
V7 direct assembly route. The fully assembled episode requires actual
approved production clips; no successful full episode assembly was claimed
during this validation.

## Verification

66 recovered tests passed (36 baseline + 15 initial V8.2 + 15 motion gate);
this was not a full remote CI run. The original 10-second proof was rechecked
without re-rendering; its hash, decode, motion and audio diagnostics matched.
New tests demonstrate rejection of short/changed/rejected or unbound clips,
mandatory external review, static and color drift warnings, and successful
decoding of a separate synthetic encoded sample. Actual private rejection
evidence and all episode materials remain outside Git.
