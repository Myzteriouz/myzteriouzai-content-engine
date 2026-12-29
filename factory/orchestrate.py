"""Single draft-only orchestrator. Explicit stage gates; zero publishing side effects.

External creative/voice model invocation is intentionally manual/connector-owned.
The runner coordinates validated handoffs and refuses offline robotic narration.
"""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path
from factory.pipeline import validate, review, digest, validate_educational_caption,validate_mystery_caption
from factory.genres import validate_genre
from factory.production import validate_production, direction
from factory.quality import audio_diagnostics
from factory.motion import validate_motion,source_hash,requests,verify_clips

ROOT=Path(__file__).resolve().parents[1]
SKILLS=("creative-metaphor-director.md","voice-director.md","human-realism-layer.md","human-video-layer.md","creative-world-team.md","animation-style-director.md","mystery-story-director.md")
def hash_obj(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def require(condition,message):
    if not condition:raise ValueError(message)
def plan(episode):
    # These are required, versioned direction inputs, not autonomous LLM agents.
    validate(episode)
    if episode.get("mode","technical")=="technical":validate_educational_caption(episode["caption"])
    else:validate_mystery_caption(episode["caption"])
    validate_genre(episode)
    if episode.get("motion"):validate_motion(episode)
    require(episode.get("retention",{}).get("cold_open_seconds")==2,"mandatory 2-second dark hook missing")
    require(episode["beats"][0]["plate"]==0 and episode["beats"][0]["end"]>=2,"first plate must cover both dark-hook seconds")
    voice=episode.get("voice_direction",{})
    require(voice.get("layer")=="human-realism-layer.md","human-realism direction missing")
    require(voice.get("director")=="voice-director.md","voice director missing")
    require(len(voice.get("micro_cues",[]))<=2,"too many voice micro-cues")
    if episode.get("motion"):
        profile=voice.get("voice_profile",{})
        require(profile.get("gender")=="male" and profile.get("register")=="medium_low" and profile.get("tone")=="warm_soothing" and 1.10<=profile.get("pace_multiplier",0)<=1.15,"deep soothing male voice profile required")
    if episode.get("production"):
        validate_production(episode)
    skills={s:digest(ROOT/s) for s in SKILLS}
    if episode.get("production"):
        for asset in ("anime-production-director.md","factory/production.py","factory/animate.py",
                      "factory/motion.py","renderer/blender_keyframes.py","renderer/cinematic_reel.py",
                      "factory/providers.py","factory/orchestrate.py","factory/quality.py","factory/pipeline.py"):
            skills[asset]=digest(ROOT/asset)
    stages=["topic_and_claim_review","world_and_metaphor","animation_art_direction","motion_choreography","technical_visual_alignment","hook_and_script","educational_caption","human_voice_direction","gate1_script_approval","visual_assets","gate2_script_images_and_caption_approval","motion_assets","human_motion_review","voice_assets","human_voice_review","render","quality_checks","gate3_exact_video_caption_approval"]
    if episode.get("production"):
        stages.insert(stages.index("gate1_script_approval"),"character_and_cinematic_production_direction")
        stages.insert(stages.index("human_motion_review"),"v7_shot_quality_review")
    packet={"episode":episode,"direction_file_hashes":skills,"stages":stages,"status":"awaiting_gate1","publish_allowed":False}
    packet["plan_sha256"]=hash_obj(packet)
    return packet
def check_voice_manifest(m,voice_file,expected_plan,expected_profile=None):
    require(m.get("plan_sha256")==expected_plan,"voice does not match approved plan")
    require(m.get("voice_sha256")==digest(voice_file),"voice asset changed")
    require(m.get("source") in {"own_recording","directed_synthetic"},"robotic fallback or unknown voice rejected")
    require(m.get("human_listening_review")=="pass","a human must listen before export approval")
    require(m.get("reviewer"),"reviewer missing")
    if expected_profile:
        require(m.get("voice_profile")==expected_profile,"voice casting or pace mismatch")
        require(m.get("casting_listening_review")=="pass","human must confirm audible tone, pace and clarity")
    return True
def storyboard(episode,plates,gate1,out):
    """Create still images only, from the exact source plates and timed script."""
    from renderer.cinematic_reel import load_plates,render_frame
    packet=plan(episode)
    require(gate1==packet["plan_sha256"],"Gate 1: exact plan approval required")
    from PIL import Image
    visual_sha=source_hash(episode,plates)
    source=load_plates(plates) if not Path(plates).is_dir() else None
    motions={r["beat"]:r for r in episode.get("motion",{}).get("shots",[])}
    fiction=episode.get("world",{}).get("fiction_label")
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
            bg=None
            if source is None and b["plate"]!=3:
                with Image.open(Path(plates)/f"beat-{i+1:02d}.png") as im:bg=im.convert("RGB")
            render_frame(source,episode["beats"],t,episode.get("scene"),background=bg,fiction_label=fiction,cinematic=bool(episode.get("production"))).save(path)
            frames.append({"beat":i+1,"timestamp":t,"start":b["start"],"end":b["end"],"headline":b["headline"],"script":b["caption"],"image":name,"image_sha256":digest(path),"motion_direction":motions.get(i+1),"production_direction":direction(episode,i+1) if episode.get("production") and i+1 in motions else None})
    result={"plan_sha256":packet["plan_sha256"],"visual_sha256":visual_sha,"renderer_sha256":digest(ROOT/"renderer/cinematic_reel.py"),"frames":frames,"art_direction":episode.get("art_direction"),"instagram_caption":episode["caption"],"status":"awaiting_gate2_storyboard_approval","publish_allowed":False}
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
    require(data.get("visual_sha256")==source_hash(episode,plates),"storyboard source images changed")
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

def build(episode,plates,voice,voice_manifest,gate1,output,*,storyboard_dir=None,gate2=None,motion_manifest=None):
    packet=plan(episode)
    require(gate1==packet["plan_sha256"],"Gate 1: exact plan approval required")
    require(storyboard_dir is not None,"Gate 2: storyboard directory required")
    storyboard_sha=verify_storyboard(episode,plates,storyboard_dir,gate2,packet["plan_sha256"])
    require(episode.get("motion"),"legacy still-pan episode; re-plan with real motion before production")
    require(episode.get("production"),"legacy motion plan; regenerate with v7 production mode")
    require(motion_manifest is not None,"approved motion assets required")
    clips=verify_clips(episode,motion_manifest,packet["plan_sha256"],storyboard_sha)
    check_voice_manifest(voice_manifest,voice,packet["plan_sha256"],episode["voice_direction"]["voice_profile"])
    audio_diagnostics(voice,episode["duration"])
    output=Path(output).resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    # Render to a temporary file, then atomically promote after validation.
    temp=output.with_name(output.stem+".part.mp4")
    ep=output.with_suffix(".episode.json")
    ep.write_text(json.dumps(episode,indent=2,ensure_ascii=False)+"\n")
    clips_path=output.with_suffix(".motion-clips.json");clips_path.write_text(json.dumps(clips))
    subprocess.run([sys.executable,str(ROOT/"renderer/cinematic_reel.py"),"--motion-clips",str(clips_path),"--plates",str(Path(plates).resolve()),"--voice",str(Path(voice).resolve()),"--episode",str(ep),"--output",str(temp)],check=True)
    pack=review(episode,temp)
    pack["audio_diagnostics"]=audio_diagnostics(temp,episode["duration"])
    subprocess.run(["ffmpeg","-v","error","-i",str(temp),"-f","null","-"],check=True)
    pack.update(production_mode=episode["production"]["mode"],production_quality_review="pass",storyboard_sha256=storyboard_sha,plan_sha256=packet["plan_sha256"],voice_sha256=digest(voice),visual_sha256=source_hash(episode,plates),motion_manifest_sha256=hash_obj(motion_manifest),motion_review=motion_manifest["human_motion_review"],voice_review=voice_manifest)
    temp.replace(output)
    output.with_suffix(".review.json").write_text(json.dumps(pack,indent=2)+"\n")
    return pack
def main():
    p=argparse.ArgumentParser()
    s=p.add_subparsers(dest="action",required=True)
    a=s.add_parser("plan");a.add_argument("episode");a.add_argument("--out",required=True)
    a=s.add_parser("storyboard");a.add_argument("episode");a.add_argument("--plates",required=True);a.add_argument("--gate1",required=True);a.add_argument("--out",required=True)
    a=s.add_parser("motion-requests");a.add_argument("episode");a.add_argument("--plates",required=True);a.add_argument("--gate1",required=True);a.add_argument("--storyboard-dir",required=True);a.add_argument("--gate2",required=True);a.add_argument("--out",required=True)
    a=s.add_parser("build");a.add_argument("episode");a.add_argument("--plates",required=True);a.add_argument("--voice",required=True);a.add_argument("--voice-manifest",required=True);a.add_argument("--motion-manifest",required=True);a.add_argument("--gate1",required=True);a.add_argument("--storyboard-dir",required=True);a.add_argument("--gate2",required=True);a.add_argument("--out",required=True)
    args=p.parse_args();episode=json.loads(Path(args.episode).read_text())
    if args.action=="plan":
        packet=plan(episode);Path(args.out).write_text(json.dumps(packet,indent=2)+"\n")
    elif args.action=="storyboard":
        packet=storyboard(episode,args.plates,args.gate1,args.out)
    elif args.action=="motion-requests":
        p=plan(episode);require(args.gate1==p["plan_sha256"],"Gate 1 approval missing")
        require(episode.get("production"),"re-plan with v7 production mode before requesting motion")
        h=verify_storyboard(episode,args.plates,args.storyboard_dir,args.gate2,p["plan_sha256"])
        packet=requests(episode,p["plan_sha256"],h);Path(args.out).write_text(json.dumps(packet,indent=2)+"\n")
    else:
        packet=build(episode,args.plates,args.voice,json.loads(Path(args.voice_manifest).read_text()),args.gate1,args.out,storyboard_dir=args.storyboard_dir,gate2=args.gate2,motion_manifest=json.loads(Path(args.motion_manifest).read_text()))
    print(json.dumps(packet,indent=2))
if __name__=="__main__":main()
