"""Fail-closed V8.2 motion review gate; no generation or publishing.
Pixel metrics are warning signals, not a classifier of character identity.
"""
import argparse
import json
import math
import subprocess
from fractions import Fraction
from pathlib import Path

import numpy as np
from .director import POLICY, canonical, require, read, sha
from zero_cost.ltx_runner import PIN, verify_jobs

REVIEW_KEYS = ("acting", "identity", "style", "cinematography", "continuity",
               "artifacts", "story_alignment", "independent_subject_motion")

def frame_metrics(frames):
    """Bounded RGB samples. Flag unusual sustained color/structure drift."""
    a = np.asarray(frames, dtype=np.float32)
    require(a.ndim == 4 and a.shape[-1] == 3 and len(a) >= 2, "not enough RGB samples")
    require(np.isfinite(a).all() and a.min() >= 0 and a.max() <= 255, "invalid RGB samples")
    drift = np.abs(a - a[0]).mean(axis=(1, 2, 3))
    adjacent = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2, 3))
    chroma = np.stack([a[..., 0] - a[..., 1], a[..., 2] - a[..., 1]], axis=-1)
    chroma_gradient = (np.abs(np.diff(chroma, axis=1)).mean(axis=(1,2,3))
                       + np.abs(np.diff(chroma, axis=2)).mean(axis=(1,2,3))) * 2
    tail = slice(max(1, len(a)//3), None)
    unusual = (drift[tail] >= 35) & (chroma_gradient[tail] >= max(16, 2*chroma_gradient[0]))
    suspicious = float(np.mean(unusual)) >= .5
    return {
        "sample_count": len(a),
        "first_frame_drift_max": round(float(drift.max()), 3),
        "adjacent_mae_mean": round(float(adjacent.mean()), 3),
        "chroma_gradient_start": round(float(chroma_gradient[0]), 3),
        "chroma_gradient_tail_median": round(float(np.median(chroma_gradient[tail])), 3),
        "sustained_color_drift_fraction": round(float(np.mean(unusual)), 3),
        "suspicious_color_drift": bool(suspicious),
        "static_warning": bool(drift.max() < 1.0),
        "interpretation": "Heuristic warning only; no identity or animation approval.",
    }

def inspect_media(path, expected_seconds):
    result = json.loads(subprocess.check_output(
        ["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)],
        timeout=30))
    v = next((s for s in result["streams"] if s["codec_type"] == "video"), None)
    require(v is not None, "no video stream")
    duration = float(v.get("duration") or result["format"]["duration"])
    require(math.isfinite(duration) and duration > 0, "invalid media duration")
    # Count native decoded frames before sampling. Do not let CFR conversion fill gaps.
    require(duration <= 15 and duration <= expected_seconds + 1, "candidate exceeds probe budget")
    rows = subprocess.check_output(
        ["ffmpeg","-v","error","-xerror","-i",str(path),"-map","0:v:0","-vsync","0",
         "-frames:v","451","-f","framemd5","-"], timeout=120, text=True)
    hashes = [row.rsplit(",", 1)[-1].strip() for row in rows.splitlines()
              if row and not row.startswith("#")]
    require(0 < len(hashes) <= 450, "invalid decoded frame budget")
    if any(stream["codec_type"] == "audio" for stream in result["streams"]):
        subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(path),"-map","0:a","-f","null","-"],
                       check=True,timeout=120,capture_output=True)
    # Sample at most 120 frames; long candidate files are rejected by duration.
    # Do not interpolate temporal samples or treat color change as valid motion.
    sampled = subprocess.check_output(["ffmpeg","-v","error","-i",str(path),
        "-t",str(min(duration, expected_seconds + 1, 15)),
        "-vf","fps=8,scale=96:160","-frames:v","120","-f","rawvideo",
        "-pix_fmt","rgb24","pipe:1"],timeout=60)
    require(len(sampled) % (96*160*3) == 0, "invalid sample stream")
    a = np.frombuffer(sampled,dtype=np.uint8).reshape(-1,160,96,3)
    metrics = frame_metrics(a) if len(a) >= 2 else {"insufficient_samples": True}
    return {"decoded_frames":len(hashes), "unique_frames":len(set(hashes)),
            "duration": round(duration,6),"width":int(v["width"]),"height":int(v["height"]),
            "fps":float(Fraction(v["r_frame_rate"])), "full_decode":"pass","motion":metrics}

def verify_direction(direction, jobs):
    digest = direction.get("direction_sha256")
    require(digest == canonical({k:v for k,v in direction.items() if k!="direction_sha256"}),
            "direction hash mismatch")
    require(direction.get("schema")=="v8.2.direction.1", "unsupported direction schema")
    for key in ("job_sha256","plan_sha256","episode_sha256"):
        require(direction.get(key)==jobs.get(key), "direction/jobs mismatch: "+key)
    require(direction.get("review_sha256")==jobs.get("approved_packet_sha256"),"review packet mismatch")
    require(all(direction.get(k)==v for k,v in POLICY.items()),"unsafe direction policy")
    shots=direction.get("shots",[])
    require([s["beat"] for s in shots] == [j["beat"] for j in jobs["jobs"]],"direction beat order mismatch")
    return digest

def candidate_gate(direction, jobs, beat, path, receipt, visual_review=None, media=None):
    """Reject nonmatching artifacts; human review is separately supplied, never fabricated.
    The optional media override exists for isolated unit tests only; production CLI decodes bytes.
    """
    dsha=verify_direction(direction,jobs)
    j=next((j for j in jobs["jobs"] if j["beat"]==beat),None)
    s=next((s for s in direction["shots"] if s["beat"]==beat),None)
    require(j is not None and s is not None,"unknown beat")
    require(s["reference_sha256"]==j["image_sha256"] and s["route"]==j["source_route"]
            and abs(s["end"]-s["start"]-j["seconds"])<.001,"shot/job mismatch")
    path=Path(path)
    actual=sha(path)
    blockers=[];warnings=[]
    expected={"beat":beat, "sha256":actual,"job_sha256":jobs["job_sha256"],
              "approved_packet_sha256":jobs["approved_packet_sha256"],"plan_sha256":jobs["plan_sha256"],
              "model":jobs["model"],"revision":PIN,"budget_inr":0,"publish_allowed":False}
    for key,value in expected.items():
        if receipt.get(key)!=value: blockers.append("unverified or mismatched receipt: "+key)
    review_label=receipt.get("visual_review")
    if isinstance(review_label,str) and "reject" in review_label.casefold():
        blockers.append("source receipt explicitly rejects this clip")
    prior=receipt.get("quality_reviews", {})
    if any(str(x).casefold() in ("rejected","fail","failed") for x in prior.values()):
        blockers.append("source quality review rejects this clip")
    try:
        media=inspect_media(path,j["seconds"]) if media is None else media
        if abs(media["duration"]-j["seconds"])>.045: blockers.append("duration differs from reviewed beat")
        if (media["width"],media["height"])!=(540,960): blockers.append("not the pinned normalized 540x960 production format")
        if abs(media["fps"]-30)>.01: blockers.append("not the pinned normalized 30 fps delivery format")
        if media.get("full_decode")!="pass": blockers.append("full decode not verified")
        if "decoded_frames" in media:
            if media["decoded_frames"] != round(j["seconds"] * 30):
                blockers.append("decoded frame count differs from reviewed beat")
            if media["unique_frames"] < media["decoded_frames"]:
                warnings.append("repeated decoded frames; verify intended holds or cadence conversion")
        if sha(path) != actual:
            blockers.append("video changed during inspection")
        m=media["motion"]
        if m.get("insufficient_samples"): blockers.append("insufficient motion samples")
        if m.get("suspicious_color_drift"): warnings.append("sustained color drift; inspect identity and corruption")
        if m.get("static_warning"): warnings.append("nearly static samples; inspect independent subject motion")
    except (subprocess.SubprocessError,ValueError,KeyError,StopIteration,OSError) as exc:
        blockers.append("media inspection failed: "+type(exc).__name__)
        media=None
    review_state="missing"
    if visual_review is not None:
        binding={"video_sha256":actual,"direction_sha256":dsha,"job_sha256":jobs["job_sha256"],"beat":beat}
        if not all(visual_review.get(k)==v for k,v in binding.items()):
            blockers.append("external visual review not bound to exact video/direction/job/beat")
        elif visual_review.get("decision")=="reject":
            blockers.append("external visual review rejected the clip");review_state="rejected"
        elif (visual_review.get("decision")=="accept_for_review_only"
              and isinstance(visual_review.get("reviewer"),str) and visual_review["reviewer"].strip()
              and all(visual_review.get("checks",{}).get(k)=="pass" for k in REVIEW_KEYS)
              and visual_review.get("warnings_acknowledged")==warnings
              and isinstance(visual_review.get("evidence"),str) and visual_review["evidence"].strip()):
            review_state="external_review_record_structurally_valid"
        else:
            blockers.append("incomplete external visual review")
    status=("blocked" if blockers else "assembly_review_only"
            if review_state=="external_review_record_structurally_valid" else "requires_visual_review")
    result={"schema":"v8.2.motion_gate.1","status":status,"beat":beat,
        "video_sha256":actual,"direction_sha256":dsha,"job_sha256":jobs["job_sha256"],
        "approved_seconds":j["seconds"],"media":media,"blockers":blockers,
        "warnings":warnings,"external_review":review_state,"human_review_authentication":"not inferred by software",
        **POLICY}
    result["gate_sha256"]=canonical(result)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--direction",required=True,type=Path)
    p.add_argument("--jobs-dir",required=True,type=Path)
    p.add_argument("--beat",required=True,type=int)
    p.add_argument("--clip",required=True,type=Path)
    p.add_argument("--receipt",required=True,type=Path)
    p.add_argument("--visual-review",type=Path)
    p.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    r=candidate_gate(read(a.direction),verify_jobs(a.jobs_dir.resolve()),a.beat,a.clip,
                     read(a.receipt),read(a.visual_review) if a.visual_review else None)
    with a.out.open("x",encoding="utf-8") as f:json.dump(r,f,indent=2);f.write("\n")
    print(json.dumps(r,indent=2))
    return 0 if r["status"]=="assembly_review_only" else 3

if __name__=="__main__":
    raise SystemExit(main())
