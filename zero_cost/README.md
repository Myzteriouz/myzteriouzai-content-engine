# V7.1: no additional monetary cost
The approved source shots, narration script and caption are retained. This
optional execution route uses local open-source LTX-Video 2B distilled
on a *user-selected free CUDA runtime* (Kaggle) and Chatterbox Nano locally.
No API keys, inference endpoints, cloud billing, subscriptions, credit purchases,
automatic publishing or static pan fallback. Free GPU access is quota-dependent
and not guaranteed. Stop on missing GPU, OOM, install/model failure, or insufficient
quota. The model inference has not been verified until real output is inspected.

## Video
From repository root:
`python -m zero_cost.prepare --approved-dir PRIVATE_REVIEW --approval EXACT_REVIEW_SHA --out PRIVATE_GPU_INPUT`.
Keep inputs and notebook private. Upload the **contents** of PRIVATE_GPU_INPUT
as a private Kaggle dataset (extract any archive before upload); attach it to a
private notebook imported from kaggle_free_gpu.ipynb. Select a free GPU, enable
internet to fetch open model weights, and don't attach any paid integrations.
Run one beat first. Review subject motion and identity; download MP4+JSON per
beat for checkpoint recovery. Use the approved image reference for every beat.
No voice recording is included in the GPU job. Never publish the dataset.

The runner checks policy, source hashes, model revision, minimum GPU memory,
duration, and output receipts. It does not claim a successful visual review.
Smaller 384x704 inference is chosen for limited free GPU hardware, then
cropped/scaled to portrait 540x960. This pinned upstream path uses BF16 and requires Ampere or newer;
Kaggle T4/P100 are not validated and the runner pauses on them. A suitable
free GPU is not guaranteed. It may also require more VRAM. Actual style can drift; reject poor clips.

## Voice (private local machine only)
Use a separate Python 3.11 environment. Follow the archived Chatterbox repository
installation instructions. Clone https://github.com/resemble-ai/chatterbox,
checkout cc812d31d4a9b05452a1b906b086f5417a4cbd4a, install its package plus CPU
PyTorch/torchaudio per official environment instructions. CPU downloads may
require several GB; no license fees. Never upload the original voice sample to
Kaggle. Choose a clean 10s segment from the user's authorized original recording.
Run:
`python -m zero_cost.narrate_nano --source /path/to/chatterbox --episode PRIVATE_REVIEW/episode.json --reference PRIVATE_REFERENCE.m4a --out PRIVATE/narration.wav`.
Use `--reference-start` if needed. The model uses the sample, not the acoustic JSON
as a speaker embedding. Listen for natural pacing, accuracy, identity and exact
beat timing. No generic substitute or fabricated review passes. Choose the
user's own spoken recording instead only if explicitly requested.

## Review-only assembly
After all real clips and narration exist:
`python -m zero_cost.assemble --episode PRIVATE_REVIEW/episode.json --jobs PRIVATE_GPU_INPUT/jobs.json --clips PRIVATE_CLIPS --voice PRIVATE/narration.wav --plates PRIVATE_REVIEW/stills --out PRIVATE/draft.mp4`.
This creates a review-only draft, never a publishing-eligible pack. Verify
narration timing and audio, and all seven human visual checks. Actual review
and existing V7 final exact video/caption approval remain mandatory.
