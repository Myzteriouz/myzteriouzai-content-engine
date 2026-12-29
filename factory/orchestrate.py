"""Single draft-only orchestrator. Explicit stage gates; zero publishing side effects.

External creative/voice model invocation is intentionally manual/connector-owned.
The runner coordinates validated handoffs and refuses offline robotic narration.
"""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path
from factory.pipeline import validate, review, digest, validate_educational_caption

ROOT=Path(__file__).resolve().parents[1]
SKILLS=("creative-metaphor-director.md","voice-director.md","human-realism-layer.md","human-video-layer.md")
def hash_obj(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def require(condition,message):
    if not condition:raise ValueError(message)
def plan(episode):
    # These are required, versioned direction inputs, not autonomous LLM agents.
    validate(episode)
    validate_educational_caption(episode["caption"])
    require(episode.get("retention",{}).get("cold_open_seconds")==2,"mandatory 2-second dark hook missing")
    require(episode["beats"][0]["plate"]==0 and episode["beats"][0]["end"]>=2,"first plate must cover both dark-hook seconds")
    voice=episode.get("voice_direction",{})
    require(voice.get("layer")=="human-realism-layer.md","human-realism direction missing")
    require(voice.get("director")=="voice-director.md","voice director missing")
    require(len(voice.get("micro_cues",[]))<=2,"too many voice micro-cues")
    skills={s:digest(ROOT/s) for s in SKILLS}
    stages=["topic_and_claim_review","metaphor_and_visual_plan","hook_and_script","educational_caption","human_voice_direction","gate1_script_approval","visual_assets","gate2_script_images_and_caption_approval","voice_assets","human_voice_review","render","quality_checks","gate3_exact_video_caption_approval"]
    packet={"episode":episode,"direction_file_hashes":skills,"stages":stages,"status":"awaiting_gate1","publish_allowed":False}
    packet["plan_sha256"]=hash_obj(packet)
    return packet
def check_voice_manifest(m,voice_file,expected_plan):
    require(m.get("plan_sha256")==expected_plan,"voice does not match approved plan")
    require(m.get("voice_sha256")==digest(voice_file),"voice asset changed")
    require(m.get("source") in {"own_recording","directed_synthetic"},"robotic fallback or unknown voice rejected")
    require(m.get("human_listening_review")=="pass","a human must listen before export approval")
    require(m.get("reviewer"),"reviewer missing")
    return True
def storyboard(episode,plates,gate1,out):
    """Create still images only, from the exact source plates and timed script."""
    from renderer.cinematic_reel import load_plates,render_frame
    packet=plan(episode)
    require(gate1==packet["plan_sha256"],"Gate 1: exact plan approval required")
    source=load_plates(plates)
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    frames=[]
    for i,b in enumerate(episode["beats"]):
        # Sample each beat, including a separate near-dark hook and late diagram.
        times=[(b["start"]+b["end"])/2]
        if i==0:times=[min(1,b["end"]/2)]+([min(b["end"]-.05,2.25)] if b["end"]>2.1 else [])
        if b["plate"]==3:times=[b["end"]-min(.1,(b["end"]-b["start"])/2)]
        for j,t in enumerate(times):
            name=f"beat-{i+1:02d}-{j+1}.png"
            path=out/name
            render_frame(source,episode["beats"],t,episode.get("scene")).save(path)
            frames.append({"beat":i+1,"timestamp":t,"start":b["start"],"end":b["end"],"headline":b["headline"],"script":b["caption"],"image":name,"image_sha256":digest(path)})
    result={"plan_sha256":packet["plan_sha256"],"visual_sha256":digest(plates),"renderer_sha256":digest(ROOT/"renderer/cinematic_reel.py"),"frames":frames,"instagram_caption":episode["caption"],"status":"awaiting_gate2_storyboard_approval","publish_allowed":False}
    result["storyboard_sha256"]=hash_obj(result)
    (out/"storyboard.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
    return result

def verify_storyboard(episode,plates,folder,gate2,expected_plan):
    require(bool(gate2),"Gate 2: script and storyboard approval required")
    folder=Path(folder)
    data=json.loads((folder/"storyboard.json").read_text())
    claimed=data.pop("storyboard_sha256",None)
    require(claimed==gate2 and hash_obj(data)==gate2,"Gate 2: storyboard approval missing or stale")
    require(data.get("plan_sha256")==expected_plan,"storyboard script changed")
    require(data.get("instagram_caption")==episode["caption"],"storyboard caption changed")
    require(data.get("visual_sha256")==digest(plates),"storyboard source images changed")
    require(data.get("renderer_sha256")==digest(ROOT/"renderer/cinematic_reel.py"),"storyboard renderer changed")
    require(data.get("status")=="awaiting_gate2_storyboard_approval","invalid storyboard state")
    beats=episode["beats"];frames=data["frames"]
    require({f["beat"] for f in frames}==set(range(1,len(beats)+1)),"storyboard missing beats")
    for f in frames:
        b=beats[f["beat"]-1]
        require((f["start"],f["end"],f["headline"],f["script"])==(b["start"],b["end"],b["headline"],b["caption"]),"storyboard script mismatch")
        require(b["start"]<=f["timestamp"]<b["end"],"storyboard time mismatch")
        name=f["image"]
        require(Path(name).name==name and name.endswith(".png"),"invalid storyboard image name")
        require(digest(folder/name)==f["image_sha256"],"storyboard frame changed")
    return claimed

def build(episode,plates,voice,voice_manifest,gate1,output,*,storyboard_dir=None,gate2=None):
    packet=plan(episode)
    require(gate1==packet["plan_sha256"],"Gate 1: exact plan approval required")
    require(storyboard_dir is not None,"Gate 2: storyboard directory required")
    storyboard_sha=verify_storyboard(episode,plates,storyboard_dir,gate2,packet["plan_sha256"])
    check_voice_manifest(voice_manifest,voice,packet["plan_sha256"])
    require(Path(plates).is_file(),"visual asset missing")
    output=Path(output).resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    # Render to a temporary file, then atomically promote after validation.
    temp=output.with_name(output.stem+".part.mp4")
    ep=output.with_suffix(".episode.json")
    ep.write_text(json.dumps(episode,indent=2,ensure_ascii=False)+"\n")
    subprocess.run([sys.executable,str(ROOT/"renderer/cinematic_reel.py"),"--plates",str(Path(plates).resolve()),"--voice",str(Path(voice).resolve()),"--episode",str(ep),"--output",str(temp)],check=True)
    pack=review(episode,temp)
    subprocess.run(["ffmpeg","-v","error","-i",str(temp),"-f","null","-"],check=True)
    pack.update(storyboard_sha256=storyboard_sha,plan_sha256=packet["plan_sha256"],voice_sha256=digest(voice),visual_sha256=digest(plates),voice_review=voice_manifest)
    temp.replace(output)
    output.with_suffix(".review.json").write_text(json.dumps(pack,indent=2)+"\n")
    return pack
def main():
    p=argparse.ArgumentParser()
    s=p.add_subparsers(dest="action",required=True)
    a=s.add_parser("plan");a.add_argument("episode");a.add_argument("--out",required=True)
    a=s.add_parser("storyboard");a.add_argument("episode");a.add_argument("--plates",required=True);a.add_argument("--gate1",required=True);a.add_argument("--out",required=True)
    a=s.add_parser("build");a.add_argument("episode");a.add_argument("--plates",required=True);a.add_argument("--voice",required=True);a.add_argument("--voice-manifest",required=True);a.add_argument("--gate1",required=True);a.add_argument("--storyboard-dir",required=True);a.add_argument("--gate2",required=True);a.add_argument("--out",required=True)
    args=p.parse_args();episode=json.loads(Path(args.episode).read_text())
    if args.action=="plan":
        packet=plan(episode);Path(args.out).write_text(json.dumps(packet,indent=2)+"\n")
    elif args.action=="storyboard":
        packet=storyboard(episode,args.plates,args.gate1,args.out)
    else:
        packet=build(episode,args.plates,args.voice,json.loads(Path(args.voice_manifest).read_text()),args.gate1,args.out,storyboard_dir=args.storyboard_dir,gate2=args.gate2)
    print(json.dumps(packet,indent=2))
if __name__=="__main__":main()
