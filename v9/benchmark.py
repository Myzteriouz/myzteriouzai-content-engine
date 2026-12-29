"""Immutable benchmark manifests and review-only receipts for the V9 hybrid studio."""
import argparse
import json
import math
from pathlib import Path
from zero_cost.ltx_runner import verify_jobs, canonical, sha
from v82.motion_gate import inspect_media

WEIGHTS = dict(identity=20, acting=20, anime_quality=15, temporal_consistency=15,
               cinematography=15, emotion=10, computational_efficiency=5)
POLICY = dict(budget_inr=0, allow_paid_services=False, allow_credit_purchases=False,
              compute="kaggle_ui_only", publish_allowed=False, production_ready=False)
# Requirements are documented configuration estimates, never measurements of local hardware.
ROUTES = {
    "animatediff": {"stage":"reference_motion","min_vram_gib":12,"status":"experimental","source":"https://huggingface.co/guoyww/animatediff-sparsectrl-rgb"},
    "anisora": {"stage":"character_acting","min_vram_gib":12,"status":"experimental","source":"https://github.com/bilibili/Index-anisora"},
    "tooncrafter": {"stage":"keyframe_inbetween","min_vram_gib":12,"status":"requires_two_keyframes","source":"https://github.com/Doubiiu/ToonCrafter"},
    "wan_vace": {"stage":"scene_motion","min_vram_gib":None,"status":"experimental","source":"https://github.com/Wan-Video/Wan2.1"},
    "rigby2d": {"stage":"skeletal_acting","min_vram_gib":None,"status":"requires_layered_art","source":"https://rigby2d.com/docs/"},
    "opentoonz": {"stage":"skeletal_acting","min_vram_gib":None,"status":"requires_layered_art","source":"https://github.com/opentoonz/opentoonz"},
    "synfig": {"stage":"skeletal_acting","min_vram_gib":None,"status":"requires_layered_art","source":"https://github.com/synfig/synfig"},
    "framer": {"stage":"keyframe_inbetween","min_vram_gib":None,"status":"requires_two_keyframes","source":"https://github.com/aim-uofa/Framer"},
    "hunyuan": {"stage":"scene_motion","min_vram_gib":14,"status":"experimental","source":"https://github.com/Tencent-Hunyuan/HunyuanVideo-1.5"},
    "framepack": {"stage":"scene_motion","min_vram_gib":6,"status":"requires_bf16","source":"https://github.com/lllyasviel/FramePack"},
    "wan22": {"stage":"scene_motion","min_vram_gib":24,"status":"experimental","source":"https://github.com/Wan-Video/Wan2.2"},
    "tooncomposer": {"stage":"keyframe_inbetween","min_vram_gib":57,"status":"requires_two_keyframes","source":"https://github.com/TencentARC/ToonComposer"},
    "ml_motion_inbetweener": {"stage":"skeletal_acting","min_vram_gib":None,"status":"noncommercial_weights","source":"https://www.cgchannel.com/2026/12/ml-motion-inbetweener-is-a-free-ai-inbetweener-for-maya-and-blender/"},
    "openbone": {"stage":"skeletal_acting","min_vram_gib":None,"status":"requires_layered_art","source":"https://github.com/UXCentury/open-bone"},
    "bone2d": {"stage":"skeletal_acting","min_vram_gib":None,"status":"requires_layered_art","source":"https://github.com/iamgatz/Bone-2D"},
    "rmib": {"stage":"skeletal_acting","min_vram_gib":None,"status":"requires_3d_rig","source":"https://huggingface.co/fernandotonon/QtMeshEditor-rmib-inbetween"},
    "ltx13b_nf4": {"stage":"scene_motion","min_vram_gib":None,"status":"requires_dual_gpu_verified","source":"https://github.com/DamnKuldeep/ltxv-13b-distilled-free-gpu-pipeline"},
    "pia": {"stage":"reference_motion","min_vram_gib":None,"status":"experimental","source":"https://github.com/open-mmlab/PIA"},
}
MODES = {
    "2d": ["rigby2d","openbone","bone2d","opentoonz","synfig","tooncrafter","framer"],
    "3d": ["rmib","ml_motion_inbetweener"],
    "generative": ["anisora","animatediff","wan_vace","hunyuan","framepack","wan22","ltx13b_nf4","pia"],
    "hybrid": ["rigby2d","openbone","bone2d","ltx13b_nf4","tooncrafter","anisora","animatediff","wan_vace","framer"],
}

def preflight(route, vram_gib, bf16=False, layered_art=False, two_keyframes=False, rig_3d=False, dual_gpu_verified=False):
    r = ROUTES[route]
    if not isinstance(vram_gib,(int,float)) or isinstance(vram_gib,bool) or not math.isfinite(vram_gib) or vram_gib < 0:
        raise ValueError("invalid per-device VRAM")
    reasons=[]
    if r["status"]=="noncommercial_weights": reasons.append("noncommercial pretrained weights not eligible for commercial-ready pipeline")
    if r["min_vram_gib"] is not None and vram_gib < r["min_vram_gib"]: reasons.append("documented configuration exceeds per-device VRAM; no unverified memory pooling")
    if r["status"]=="requires_bf16" and not bf16: reasons.append("BF16-capable hardware not confirmed")
    if r["status"]=="requires_layered_art" and not layered_art: reasons.append("approved layered character artwork and rig missing")
    if r["status"]=="requires_two_keyframes" and not two_keyframes: reasons.append("second same-shot action keyframe missing")
    if r["status"]=="requires_3d_rig" and not rig_3d: reasons.append("compatible approved humanoid 3D rig and key poses missing")
    if r["status"]=="requires_dual_gpu_verified" and not dual_gpu_verified: reasons.append("verify two devices, memory placement, model license and offline prompt path before running")
    return {"route":route,"stage":r["stage"],"status":"blocked_preflight" if reasons else "eligible_for_experiment",
            "reasons":reasons,"rendered":False,**POLICY}

def manifest(root, approval, beat, mode):
    jobs=verify_jobs(Path(root))
    if jobs["approved_packet_sha256"]!=approval: raise ValueError("approval hash mismatch")
    selected=[j for j in jobs["jobs"] if j["beat"]==beat]
    if len(selected)!=1: raise ValueError("unknown beat")
    if mode not in MODES: raise ValueError("unknown mode")
    j=selected[0]
    result={"schema":"v9.benchmark.1","beat":beat,"job_sha256":jobs["job_sha256"],
            "approved_packet_sha256":approval,"reference_sha256":j["image_sha256"],
            "seed":j["seed"],"mode":mode,"routes":MODES[mode],"diagnostic_seconds":2,
            "reference_policy":"same approved still; new action keyframes require distinct review",
            **POLICY}
    return {**result,"benchmark_sha256":canonical(result)}

def validate_manifest(m):
    if m.get("benchmark_sha256")!=canonical({k:v for k,v in m.items() if k!="benchmark_sha256"}):
        raise ValueError("benchmark checksum mismatch")
    if m.get("schema")!="v9.benchmark.1" or any(m.get(k)!=v for k,v in POLICY.items()):
        raise ValueError("unsafe benchmark policy")
    if m.get("mode") not in MODES or m.get("routes")!=MODES[m["mode"]]: raise ValueError("invalid route list")

def inspect_candidate(m, route, path, source):
    validate_manifest(m)
    if route not in m["routes"]: raise ValueError("unregistered route")
    path=Path(path)
    required={"route":route,"beat":m["beat"],"job_sha256":m["job_sha256"],"reference_sha256":m["reference_sha256"],
              "sha256":sha(path),"budget_inr":0,"publish_allowed":False,"production_ready":False}
    if any(source.get(k)!=v for k,v in required.items()): raise ValueError("candidate receipt mismatch")
    if source.get("status")!="rendered_pending_visual_review": raise ValueError("source not an unreviewed render")
    metrics=inspect_media(path,m["diagnostic_seconds"])
    reasons=[]
    if abs(metrics["duration"]-m["diagnostic_seconds"])>.15: reasons.append("diagnostic duration mismatch")
    if metrics["motion"].get("static_warning") or metrics["motion"].get("insufficient_samples"): reasons.append("static or insufficient motion")
    if metrics["motion"].get("suspicious_color_drift"): reasons.append("suspicious sustained color drift")
    return {"schema":"v9.candidate.1","benchmark_sha256":m["benchmark_sha256"],"route":route,
            "video_sha256":required["sha256"],"media":metrics,"blockers":reasons,
            "status":"rejected_automated_quality" if reasons else "pending_external_review",**POLICY}

def score(candidate, review):
    if candidate.get("status")!="pending_external_review" or candidate.get("blockers"):
        raise ValueError("candidate not eligible")
    for k in ("benchmark_sha256","video_sha256","route"):
        if review.get(k)!=candidate.get(k): raise ValueError("review not bound to candidate")
    if not review.get("reviewer") or not review.get("evidence"): raise ValueError("external review required")
    ratings=review.get("ratings",{})
    if set(ratings)!=set(WEIGHTS) or any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=10 for v in ratings.values()):
        raise ValueError("complete finite scores from 0 to 10 required")
    total=round(sum(WEIGHTS[k]*ratings[k]/10 for k in WEIGHTS),2)
    hard=all(review.get("checks",{}).get(k)=="pass" for k in ("identity","independent_subject_motion","no_artifacts","story_alignment","license_verified"))
    return {"score":total,"status":"review_candidate_only" if total>=85 and hard else "rejected_visual_quality",
            "production_ready":False,"publish_allowed":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jobs-dir",required=True,type=Path); p.add_argument("--approval",required=True)
    p.add_argument("--beat",required=True,type=int); p.add_argument("--mode",choices=MODES,default="hybrid")
    p.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    if a.out.resolve().is_relative_to(a.jobs_dir.resolve()): raise ValueError("do not mutate approved inputs")
    m=manifest(a.jobs_dir,a.approval,a.beat,a.mode)
    with a.out.open("x") as f: json.dump(m,f,indent=2)

if __name__=="__main__": main()
