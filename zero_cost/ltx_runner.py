"""Run official local LTX inference on user-selected free CUDA compute.
Never calls hosted inference APIs or purchases compute. Each valid clip is checkpointed.
"""
import argparse, hashlib, json, pathlib, shutil, subprocess, sys, tempfile
PIN="50f0aef1297574a4b29acbdb874e3a363a6d5f2e"
CONFIG="configs/ltxv-2b-0.9.6-distilled.yaml"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(p):return hashlib.sha256(json.dumps(p,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest()
def verify_jobs(root):
    p=json.loads((root/"jobs.json").read_text());h=p.pop("job_sha256")
    if canonical(p)!=h:raise ValueError("jobs checksum mismatch")
    p["job_sha256"]=h
    if p["budget_inr"]!=0 or p["allow_paid_services"] is not False or p["allow_credit_purchases"] is not False or p["model"]!="ltxv-2b-0.9.6-distilled" or p["publish_allowed"] is not False:raise ValueError("zero-cost policy violated")
    for j in p["jobs"]:
        image=(root/j["image"]).resolve()
        if not image.is_relative_to(root.resolve()) or sha(image)!=j["image_sha256"]:raise ValueError("reference hash mismatch")
        if j["num_frames"]%8!=1 or j["width"]%32 or j["height"]%32:raise ValueError("invalid LTX dimensions")
    return p
def require_gpu():
    import torch
    if not torch.cuda.is_available():raise SystemExit("PAUSED: no free CUDA GPU selected. No paid fallback.")
    vram=torch.cuda.get_device_properties(0).total_memory/2**30
    if torch.cuda.get_device_capability(0)[0]<8:raise SystemExit("PAUSED: pinned BF16 model requires Ampere or newer; T4/P100 are not validated. No paid fallback.")
    if vram<11:raise SystemExit(f"PAUSED: GPU has {vram:.1f} GiB; choose a suitable free device.")
    return {"gpu":torch.cuda.get_device_name(0),"vram_gib":round(vram,2)}
def probe(p):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(p)]))
def normalize(src,dest,seconds):
    # Encode standard 9:16 video; do not loop, freeze or pad a too-short shot.
    v=next(x for x in probe(src)["streams"] if x["codec_type"]=="video")
    duration=float(v.get("duration") or probe(src)["format"]["duration"])
    if duration<seconds-.045:raise ValueError("generated motion shorter than approved duration")
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(src),"-an","-t",str(seconds),
        "-vf","scale=540:960:force_original_aspect_ratio=increase,crop=540:960,fps=30",
        "-c:v","libx264","-threads","2","-crf","18","-pix_fmt","yuv420p",str(dest)],check=True)
def run(root,source,out,beat=None):
    jobs=verify_jobs(root);gpu=require_gpu()
    if subprocess.check_output(["git","-C",str(source),"rev-parse","HEAD"],text=True).strip()!=PIN:raise ValueError("unverified LTX revision")
    out.mkdir(parents=True,exist_ok=True)
    for j in jobs["jobs"]:
        if beat and j["beat"]!=beat:continue
        name=f"beat-{j['beat']:02d}";dest=out/(name+".mp4");receipt=out/(name+".json")
        if dest.exists() and receipt.exists():
            r=json.loads(receipt.read_text())
            if r["job_sha256"]==jobs["job_sha256"] and r["sha256"]==sha(dest):print("CHECKPOINT",name);continue
            raise ValueError("existing receipt conflicts with job")
        if dest.exists() or receipt.exists():raise ValueError("partial checkpoint; inspect rather than overwrite")
        with tempfile.TemporaryDirectory(prefix=name+"-",dir=out) as temp:
            t=pathlib.Path(temp)
            import yaml
            config=yaml.safe_load((source/CONFIG).read_text())
            config["prompt_enhancement_words_threshold"]=0
            conf=t/"pipeline.yaml";conf.write_text(yaml.safe_dump(config))
            cmd=[sys.executable,str(source/"inference.py"),"--pipeline_config",str(conf),"--offload_to_cpu","true","--prompt",j["prompt"],
                "--conditioning_media_paths",str((root/j["image"]).resolve()),"--conditioning_start_frames","0",
                "--height",str(j["height"]),"--width",str(j["width"]),"--num_frames",str(j["num_frames"]),
                "--frame_rate",str(j["frame_rate"]),"--seed",str(j["seed"]),"--output_path",str(t)]
            print("GENERATING",name,flush=True)
            subprocess.run(cmd,cwd=source,check=True)
            found=list(t.rglob("*.mp4"))
            if len(found)!=1:raise ValueError("expected exactly one generated MP4, inspect model output")
            partial=t/"normalized.mp4"
            normalize(found[0],partial,j["seconds"]);partial.replace(dest)
        r={"beat":j["beat"],"path":dest.name,"sha256":sha(dest),"job_sha256":jobs["job_sha256"],
           "plan_sha256":jobs["plan_sha256"],"approved_packet_sha256":jobs["approved_packet_sha256"],
           "model":jobs["model"],"revision":PIN,"gpu":gpu,"budget_inr":0,
           "quality_reviews":{x:"pending" for x in ("acting","identity","style","cinematography","continuity","artifacts","story_alignment")},
           "publish_allowed":False}
        receipt.write_text(json.dumps(r,indent=2)+"\n")
        print("SAVED FOR HUMAN REVIEW",name,flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--jobs-dir",required=True,type=pathlib.Path);p.add_argument("--source",required=True,type=pathlib.Path);p.add_argument("--out",required=True,type=pathlib.Path);p.add_argument("--beat",type=int)
    a=p.parse_args();run(a.jobs_dir.resolve(),a.source.resolve(),a.out.resolve(),a.beat)
if __name__=="__main__":main()
