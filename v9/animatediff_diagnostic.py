"""Pinned, review-only reproduction of the rejected V9 SparseCtrl test.

Not an approved production engine. Retain evidence; rerun only for diagnostics.
Use inside an explicitly confirmed free private Kaggle notebook.
"""
import gc
import json
import time
from pathlib import Path
from zero_cost.ltx_runner import verify_jobs, sha

REVISIONS = {
    "stable-diffusion-v1-5/stable-diffusion-v1-5":"451f4fe16113bff5a5d2269ed5ad43b0592e9a14",
    "guoyww/animatediff-motion-adapter-v1-5-3":"2e8139b1d1269fd8a21deb96ad19455e187692eb",
    "guoyww/animatediff-sparsectrl-rgb":"b8003d681d813c095e459b9141122894daff2d13",
}

def run(root, approval, beat, output, prompt, confirmed_free=False):
    if not confirmed_free: raise ValueError("confirm free Kaggle UI session")
    import os
    import torch
    import numpy as np
    import diffusers
    from PIL import Image, ImageOps
    from diffusers import AnimateDiffSparseControlNetPipeline, MotionAdapter, SparseControlNetModel, DPMSolverMultistepScheduler
    from diffusers.utils import export_to_video
    if not os.environ.get("KAGGLE_KERNEL_RUN_TYPE") or not torch.cuda.is_available():
        raise ValueError("Kaggle CUDA required")
    if diffusers.__version__!="0.35.2": raise ValueError("unverified Diffusers version")
    root,output=Path(root).resolve(),Path(output).resolve()
    if output.is_relative_to(root): raise ValueError("keep original assets unchanged")
    jobs=verify_jobs(root)
    if jobs["approved_packet_sha256"]!=approval: raise ValueError("approval mismatch")
    matches=[j for j in jobs["jobs"] if j["beat"]==beat]
    if len(matches)!=1: raise ValueError("unknown beat")
    j=matches[0]; output.mkdir(parents=True,exist_ok=True)
    dest=output/f"diagnostic-animatediff-{beat:02d}.mp4"
    rec=output/f"diagnostic-animatediff-{beat:02d}.json"
    if dest.exists() or rec.exists(): raise ValueError("retain prior evidence; choose new directory")
    report=dict(route="animatediff",method="AnimateDiff SparseCtrl RGB",beat=beat,budget_inr=0,publish_allowed=False,
                production_ready=False,job_sha256=jobs["job_sha256"],reference_sha256=j["image_sha256"],
                gpu=torch.cuda.get_device_name(0),model_revisions=REVISIONS,status="running")
    rec.write_text(json.dumps(report,indent=2)); start=time.monotonic()
    try:
        base,motion,ctrl=REVISIONS
        adapter=MotionAdapter.from_pretrained(motion,revision=REVISIONS[motion],torch_dtype=torch.float16)
        controlnet=SparseControlNetModel.from_pretrained(ctrl,revision=REVISIONS[ctrl],torch_dtype=torch.float16)
        pipe=AnimateDiffSparseControlNetPipeline.from_pretrained(base,revision=REVISIONS[base],motion_adapter=adapter,
                controlnet=controlnet,torch_dtype=torch.float16,use_safetensors=True)
        pipe.scheduler=DPMSolverMultistepScheduler.from_config(pipe.scheduler.config,beta_schedule="linear",
                algorithm_type="dpmsolver++",use_karras_sigmas=True)
        pipe.enable_model_cpu_offload(); pipe.vae.enable_slicing()
        image=ImageOps.fit(Image.open(root/j["image"]).convert("RGB"),(320,576))
        tick=time.monotonic()
        frames=pipe(prompt=prompt,negative_prompt="identity change, extra limbs, warped face, flicker, artifacts, 3d render, photorealistic, blurry, text, watermark",
                    conditioning_frames=image,controlnet_frame_indices=[0],controlnet_conditioning_scale=1.0,
                    width=320,height=576,num_frames=16,num_inference_steps=20,guidance_scale=6.0,
                    generator=torch.Generator("cpu").manual_seed(j["seed"])).frames[0]
        if len(frames)!=16: raise ValueError("unexpected frame count")
        export_to_video(frames,str(dest),fps=8)
        a=np.asarray([np.asarray(f.convert("RGB")) for f in frames])
        report.update(status="rendered_pending_visual_review",sha256=sha(dest),width=320,height=576,
                      fps=8,seconds=2,frames=16,inference_seconds=round(time.monotonic()-tick,2),
                      motion_mae=float(np.abs(np.diff(a.astype(float),axis=0)).mean()))
    except Exception as e:
        report.update(status="rejected_runtime_configuration",error=type(e).__name__)
    finally:
        report["elapsed_seconds"]=round(time.monotonic()-start,2)
        rec.write_text(json.dumps(report,indent=2)); gc.collect(); torch.cuda.empty_cache()
    return report
