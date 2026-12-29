"""Single draft-only orchestrator. Explicit stage gates; zero publishing side effects.

External creative/voice model invocation is intentionally manual/connector-owned.
The runner coordinates validated handoffs and refuses offline robotic narration.
"""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path
from factory.pipeline import validate, review, digest

ROOT=Path(__file__).resolve().parents[1]
SKILLS=("creative-metaphor-director.md","voice-director.md","human-realism-layer.md","human-video-layer.md")
def hash_obj(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def require(condition,message):
    if not condition:raise ValueError(message)
def plan(episode):
    # These are required, versioned direction inputs, not autonomous LLM agents.
    validate(episode)
    require(episode.get("retention",{}).get("cold_open_seconds")==2,"mandatory 2-second dark hook missing")
    require(episode["beats"][0]["plate"]==0 and episode["beats"][0]["end"]>=2,"first plate must cover both dark-hook seconds")
    voice=episode.get("voice_direction",{})
    require(voice.get("layer")=="human-realism-layer.md","human-realism direction missing")
    require(voice.get("director")=="voice-director.md","voice director missing")
    require(len(voice.get("micro_cues",[]))<=2,"too many voice micro-cues")
    skills={s:digest(ROOT/s) for s in SKILLS}
    stages=["topic_and_claim_review","metaphor_and_visual_plan","hook_and_script","human_voice_direction","gate1_script_approval","visual_and_voice_assets","human_voice_review","render","quality_checks","gate2_exact_video_caption_approval"]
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
def build(episode,plates,voice,voice_manifest,gate1,output):
    packet=plan(episode)
    require(gate1==packet["plan_sha256"],"Gate 1: exact plan approval required")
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
    pack.update(plan_sha256=packet["plan_sha256"],voice_sha256=digest(voice),visual_sha256=digest(plates),voice_review=voice_manifest)
    temp.replace(output)
    output.with_suffix(".review.json").write_text(json.dumps(pack,indent=2)+"\n")
    return pack
def main():
    p=argparse.ArgumentParser()
    s=p.add_subparsers(dest="action",required=True)
    a=s.add_parser("plan");a.add_argument("episode");a.add_argument("--out",required=True)
    a=s.add_parser("build");a.add_argument("episode");a.add_argument("--plates",required=True);a.add_argument("--voice",required=True);a.add_argument("--voice-manifest",required=True);a.add_argument("--gate1",required=True);a.add_argument("--out",required=True)
    args=p.parse_args();episode=json.loads(Path(args.episode).read_text())
    if args.action=="plan":
        packet=plan(episode);Path(args.out).write_text(json.dumps(packet,indent=2)+"\n")
    else:
        packet=build(episode,args.plates,args.voice,json.loads(Path(args.voice_manifest).read_text()),args.gate1,args.out)
    print(json.dumps(packet,indent=2))
if __name__=="__main__":main()
