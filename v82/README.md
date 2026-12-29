# V8.2 — hybrid cinematic direction (zero spend, review only)

This additive module does not replace V7 approval hashes, V8 adapters, or the
V7.1 pinned LTX runner. It does not access any paid service, billing API,
remote GPU, account credentials, or Instagram publication endpoint.
Original reference techniques (controlled contrast, framing changes, practical
lighting, brief mixed-media treatment and independent subject motion) are used
without reconstructing a particular third-party clip, character or soundtrack.

## 1. New story proposals

`python -m v82.design --template private/template.json --out private/proposal.json`

Template schema: theme (`mystery`, `industrial`, `wonder`, `melancholy`), cast
(array of id + identity_anchor), shots (array of emotion, seconds, subject,
action, start_pose, end_pose, purpose, optional cast_ids and route). Emotions:
anticipation, curiosity, scale, tension, revelation, reflection. A brief
ink_accent is allowed only for tension/revelation with an ink_reason.

The output gives a palette, shot duration, lens, framing, motivated camera,
lighting, effects, transitions and identity anchors. It is only a proposal;
obtain explicit plan/storyboard approvals before any episode motion production.
No camera-only action, unknown character, unmotivated ink transition or paid
engine is accepted.

## 2. Original cinematic proof (not a production scene)

```sh
python -m v82.proof --out private/The_Last_Signal.mp4 --native-height 480 --threads 2 --samples 8
```

An original mechanical probe explores a slate-and-bronze observatory. Genuine
Blender mesh motion: body translation, hinged sensor arms, two rotating
gimbals, crystal, dust, moving illumination and three camera positions.
A brief frame-dependent 2D brush accent at the first cut is created locally;
FFmpeg denoises, grades, upscales, embeds original non-musical noise/swish
effects and writes portrait H.264/AAC at 30 fps. Native geometry renders at
12 fps; output is 30 fps and not native 720p detail. This is not a general
character or text-to-video model, and the sample has no narration/music.
The look is stylized, not photorealistic or commercial anime quality.

Requirements: Python 3.11+,
Pillow, NumPy, Blender 4.x CPU Cycles, FFmpeg with libx264 and FFprobe.
Start with two threads, 320/480 native height and 8 samples. More samples
reduce noise, with a time cost; no model download. This path deliberately
does not request GPU-only Eevee or assume OpenImageDenoise support.
No low-end-laptop timing claim; test on the actual laptop.

For constrained hosts, render bounded frame ranges with the same scene settings:
```sh
V82_START_FRAME=0 V82_MAX_FRAMES=10 V82_THREADS=2 V82_SAMPLES=8 blender -b --disable-autoexec -t 2 --python-exit-code 1 --python v82/blender_worker.py -- private/frames 270 480 12
# Repeat consecutive ranges through 120; never mix scene/configuration versions.
python -m v82.proof --frames private/frames --out private/The_Last_Signal.mp4
```

The proof checks all 120 frame names, native shape, output duration, audio peak,
three within-shot motion segments, decode and hashes; review remains pending.
A pixel-motion check cannot prove subject semantics or creative quality.
Existing frames are only for original proof composition, never approval evidence
for a production episode.

## 3. Apply to an existing approved episode without changing it

```sh
python -m v82.director --packet private/v7-approval --jobs private/v7-1-jobs \
  --original-episode private/earlier-approved/episode.json --out private/direction.json
```

This preserves the exact reviewed motion prompts, routes, script, caption, lens,
cast, composition, performance, environment movement, lighting and effects.
Checks every manifest and job hash, all reference bytes in both bundles,
episode and caption, chronological durations, contiguous beat order, route and
unique reference per shot. The output is a private, hash-bound direction
overlay, not a new/modified approval or new generation job. If a new camera,
asset, route or style is proposed, prepare a separate proposal and ask for
explicit approval under the existing gates. No fabricated approval or
production clip, and no substitution of a different model or still-pan.
Existing LTX workflow stays unchanged and requires actual authorized free
CUDA compute, verified clips and human shot review.

Voice remains in the authorized existing V8/V7.1 workflow. This overlay does
not synthesize, clone or publish a voice. Final composition must use the
existing approved voice review and exact final video/caption approval.
All artifacts from actual episodes and user voice files stay private.

## Testing
`python -m unittest discover -s tests -v`

Includes synthetic, non-private fixtures; V8.2 hash/route/timeline/paid
policy rejection, original narrative preservation, camera and cast direction
checks, moving ink treatment, audio content, missing-frame rejection,
and existing V8 regression. Review the actual proof with the operator.

## 4. Mandatory V8.2 shot gate before review-only assembly

For actual approved video jobs, run one beat at a time and use the
[fail-closed motion gate and guarded assembly](MOTION_GATE.md). Do not treat
high pixel motion or a decoded video as evidence of identity, valid acting,
or final approval. The original proof remains a separate demonstration.

## Free GPU diagnostic fallback (PIA)

See [PIA diagnostic preview](../zero_cost/PIA_PREVIEW.md) for the tested free
Kaggle image-to-video experiment, raw flicker rejection and reference-locked
color gate. This is not an approved V8.2 production renderer or assembly input.

## V9 hybrid benchmarking

See [V9 Hybrid Anime Studio](../v9/README.md) for independent stage routing,
actual rejected-configuration evidence, source/license preflight blockers,
and the new review-only benchmark contract. V8.2 assembly remains unchanged.
