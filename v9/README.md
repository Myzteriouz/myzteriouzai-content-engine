# V9 Hybrid Anime Studio — review-only foundation

V9 adds a stage-based route registry, immutable approved-beat benchmark
manifests, preflight blockers, candidate decode/motion inspection and
weighted external visual review. It does not substitute for V8.2 guarded
assembly, creative approvals, or approval of the exact final video/caption.
No paid APIs or credits. All production experiments run through the private
Kaggle UI; no Kaggle API credentials required. Local code tests are separate.

## Experimental evidence

A new actual first-beat AnimateDiff + RGB SparseCtrl run used the approved
reference, FP16, CPU offload, 20 steps, 320×576, 16 frames at 8 fps, one
Tesla T4, 61.87 seconds inference. All frames decoded. First frame was
recognizable, but subsequent sampled frames had visually corrupt, saturated
stripes and lost character identity. Decoded Lab luma standard deviation
35.255; adjacent pixel MAE 79.936. This configuration is **rejected**;
large pixel movement is not acting. Raw evidence stays in private notebook.
The pinned diagnostic runner reproduces the configuration, not a quality pass.
Earlier LTX 2B attempts and raw PIA were rejected; stabilized PIA is only
a limited 2-second preview (not production). No model has passed the
85/100 externally reviewed production-quality target.

## New alternatives: evidence and constraints

- [Rigby2D](https://rigby2d.com/docs/) / [OpenBone](https://github.com/UXCentury/open-bone)
  / [Bone-2D](https://github.com/iamgatz/Bone-2D): useful for controllable
  2D motion, with layered assets and authored rig poses. OpenBone documents
  local video-to-rig pose tracking. Current approved storyboard is flattened;
  layered character art and a second same-shot action keyframe are missing.
  Do not substitute the next narrative beat as the endpoint.
- [RMIB](https://huggingface.co/fernandotonon/QtMeshEditor-rmib-inbetween):
  13.2 MB ONNX weights, CC BY 4.0 per model card; 22 core humanoid joints.
  Candidate for 3D rig poses, not image-to-video or facial animation.
- [ML Motion Inbetweener](https://www.cgchannel.com/2026/12/ml-motion-inbetweener-is-a-free-ai-inbetweener-for-maya-and-blender/):
  supplied weights are CC BY-NC, unsuitable for commercial-ready workflow.
- [ToonComposer](https://github.com/TencentARC/ToonComposer): documented
  480p/61-frame configuration requires about 57 GB VRAM. Blocked on T4.
- [ToonCrafter](https://github.com/Doubiiu/ToonCrafter) and
  [Framer](https://github.com/aim-uofa/Framer): authored first/last action
  poses needed. Do not use interpolation to fabricate new subject action.
- [LTX 13B NF4 experiment](https://github.com/DamnKuldeep/ltxv-13b-distilled-free-gpu-pipeline):
  upstream reports working with two T4 devices and ~8.5 GB transformer
  weights. Different from failed 2B path. Needs source/model license review,
  explicit memory placement, skip hosted prompt enhancer and paid services;
  no production adoption without an actual matching private render.
- [The Anime Scripter](https://github.com/NevermindNilas/TheAnimeScripter):
  postprocessing only; interpolate after identity/motion pass. Never smooth
  corruption into a false pass; preserve intentional animation holds and
  original duration. AGPL code obligations require review before integrating.
- [AniSora](https://github.com/bilibili/Index-anisora), Wan VACE, Hunyuan:
  separate experiments pending. Published requirements do not establish
  reliable performance on our hardware. Wan 2.2 standard 5B and FramePack
  default path have hardware limitations; do not simply sum VRAM.
- LocalFit defaults to API credentials and local Blender; incompatible with
  Kaggle UI-only compute workflow as supplied. Named AnimeForge, Anime-Studio,
  script-to-screen, AnimeAdapter, SnapRef and other suggested orchestration
  projects not independently located or verified in this review, so no
  installation or execution. Prefer official repositories and model cards.

## Benchmark contract

Generate a private manifest using the exact existing approval checksum.
```sh
python -m v9.benchmark --jobs-dir PRIVATE_APPROVED_JOBS --approval EXACT_HASH --beat 1 --mode hybrid --out PRIVATE_BENCHMARK.json
```
Four routes (2D, 3D, generative, hybrid) share the existing approved reference.
Record preflight blockers separately from actual runtime or visual rejections.
Use `inspect_candidate` on an actual source receipt and video; then only a
distinct external review bound to the exact hashes can provide the weighted
score. Even 100/100 cannot authorize publishing or production assembly.
No raw voice reference, still images, private notebook paths or job hashes
belong in the public repository.

## Next experiment

Prepare a separate, reference-locked layered artwork/action-pose packet
for review, with editable head, eyes, hair, cloak, torso and background.
Use independent joint animation, expressions and meaningful pose changes,
not static camera pans. Preserve existing creative approval; approval of
new keyframes/rig assets is additional, not silently inherited.
