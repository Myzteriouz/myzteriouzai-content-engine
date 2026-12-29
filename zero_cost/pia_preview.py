"""Experimental PIA diagnostic, never an approved production clip."""
import argparse
import hashlib
import json
from pathlib import Path

from zero_cost.ltx_runner import verify_jobs, sha

BASE = "stable-diffusion-v1-5/stable-diffusion-v1-5"
BASE_REV = "451f4fe16113bff5a5d2269ed5ad43b0592e9a14"
ADAPTER = "openmmlab/PIA-condition-adapter"
ADAPTER_REV = "e26de96e40fbbce394df97da148ad4b48c82f190"


def approved_beat(root, approval, beat):
    jobs = verify_jobs(root)
    if jobs["approved_packet_sha256"] != approval:
        raise ValueError("approval checksum mismatch")
    matches = [j for j in jobs["jobs"] if j["beat"] == beat]
    if len(matches) != 1:
        raise ValueError("exactly one approved beat required")
    return jobs, matches[0]


def require_free_gpu(confirmed):
    if not confirmed:
        raise ValueError("select a free Kaggle GPU in the UI; no paid fallback")
    import os
    import torch
    if not os.environ.get("KAGGLE_KERNEL_RUN_TYPE") or not torch.cuda.is_available():
        raise RuntimeError("PAUSED: no verified Kaggle CUDA environment")
    return torch.cuda.get_device_name(0)


def stabilize(frames):
    """Match each RGB frame's Lab channel distributions to frame zero."""
    import cv2
    import numpy as np
    data = np.asarray(frames)
    if data.ndim != 4 or data.shape[-1] != 3 or len(data) < 2 or data.dtype != np.uint8:
        raise ValueError("expected multiple uint8 RGB frames")
    labs = [cv2.cvtColor(f, cv2.COLOR_RGB2LAB) for f in data]
    reference = labs[0]
    corrected = [data[0].copy()]
    for lab in labs[1:]:
        matched = np.empty_like(lab)
        for c in range(3):
            source_hist = np.bincount(lab[..., c].ravel(), minlength=256)
            target_hist = np.bincount(reference[..., c].ravel(), minlength=256)
            target_cdf = np.cumsum(target_hist) / target_hist.sum()
            source_cdf = np.cumsum(source_hist) / source_hist.sum()
            lut = np.searchsorted(target_cdf, source_cdf, side="left").clip(0, 255).astype(np.uint8)
            matched[..., c] = lut[lab[..., c]]
        corrected.append(cv2.cvtColor(matched, cv2.COLOR_LAB2RGB))
    fixed = np.stack(corrected)
    raw_std = float(np.std([f[..., 0].mean() for f in labs]))
    fixed_std = float(np.std([cv2.cvtColor(f, cv2.COLOR_RGB2LAB)[..., 0].mean() for f in fixed]))
    motion = float(np.abs(np.diff(fixed.astype(np.float32), axis=0)).mean())
    passed = motion >= 0.3 and fixed_std <= 2.0 and (raw_std < 2.0 or fixed_std <= 0.5 * raw_std)
    return fixed, {
        "raw_lab_luma_std": raw_std, "corrected_lab_luma_std": fixed_std,
        "interframe_rgb_mae": motion,
        "raw_status": "rejected_global_flicker" if raw_std >= 2 else "unreviewed",
        "corrected_status": "experimental_preview_only" if passed else "rejected_quality",
        "production_ready": False, "publish_allowed": False,
    }


def run(root, approval, beat, output, confirmed=False, diagnostic_prompt=None):
    jobs, j = approved_beat(root, approval, beat)
    gpu = require_free_gpu(confirmed)
    import numpy as np
    import torch
    import diffusers
    from diffusers import PIAPipeline, MotionAdapter, EulerDiscreteScheduler
    from diffusers.utils import export_to_video
    from PIL import Image

    if diffusers.__version__ != "0.35.2":
        raise ValueError("use verified diffusers 0.35.2")
    output = output.resolve()
    if output == root.resolve() or output.is_relative_to(root.resolve()):
        raise ValueError("use a separate diagnostic output directory")
    output.mkdir(parents=True, exist_ok=True)
    raw, fixed, receipt = (
        output / f"diagnostic-pia-{beat:02d}-{suffix}"
        for suffix in ("RAW.mp4", "COLOR_LOCKED.mp4", "receipt.json")
    )
    if any(p.exists() for p in (raw, fixed, receipt)):
        raise ValueError("diagnostic checkpoint exists; do not overwrite evidence")
    prompt = diagnostic_prompt or j["prompt"]
    adapter = MotionAdapter.from_pretrained(ADAPTER, revision=ADAPTER_REV, torch_dtype=torch.float16)
    pipe = PIAPipeline.from_pretrained(BASE, revision=BASE_REV, motion_adapter=adapter, torch_dtype=torch.float16)
    pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, beta_schedule="linear")
    pipe.enable_model_cpu_offload()
    pipe.enable_vae_slicing()
    image = Image.open(root / j["image"]).convert("RGB").resize((320, 576), Image.Resampling.LANCZOS)
    result = pipe(image=image, prompt=prompt, height=576, width=320, num_frames=16,
                  num_inference_steps=20, guidance_scale=6.0, motion_scale=0, output_type="pil",
                  generator=torch.Generator(device="cpu").manual_seed(j["seed"])).frames[0]
    frames = np.asarray([np.asarray(f.convert("RGB")) for f in result], dtype=np.uint8)
    if frames.shape != (16, 576, 320, 3):
        raise ValueError("unexpected diagnostic frame geometry")
    export_to_video([Image.fromarray(f) for f in frames], str(raw), fps=8)
    stabilized, gate = stabilize(frames)
    export_to_video([Image.fromarray(f) for f in stabilized], str(fixed), fps=8)
    report = dict(gate, kind="diagnostic_pia_preview", beat=beat, gpu=gpu, budget_inr=0,
                  job_sha256=jobs["job_sha256"], approved_packet_sha256=approval,
                  prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                  adapter_revision=ADAPTER_REV, base_revision=BASE_REV,
                  width=320, height=576, fps=8, frames=16, seconds=2,
                  raw_sha256=sha(raw), corrected_sha256=sha(fixed),
                  human_review="pending", production_ready=False, publish_allowed=False)
    receipt.write_text(json.dumps(report, indent=2) + "\n")
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jobs-dir", type=Path, required=True)
    p.add_argument("--approval", required=True)
    p.add_argument("--beat", type=int, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--confirm-free-kaggle", action="store_true")
    p.add_argument("--diagnostic-prompt")
    a = p.parse_args()
    print(json.dumps(run(a.jobs_dir, a.approval, a.beat, a.out,
                         a.confirm_free_kaggle, a.diagnostic_prompt), indent=2))


if __name__ == "__main__":
    main()
