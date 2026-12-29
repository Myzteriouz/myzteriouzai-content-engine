"""Gated local Blender worker launcher for approved per-beat motion shots.
A scene artist supplies original .blend modeling/materials and explicit keyframes.
"""
import argparse,json,subprocess,math
from pathlib import Path
from factory.orchestrate import plan,verify_storyboard,require,ROOT
from factory.motion import validate_motion,check_clip
from factory.pipeline import digest
def validate_spec(spec,seconds):
    require(abs(float(spec["duration"])-seconds)<.001,"keyframes duration mismatch")
    require(bool(spec["tracks"]),"no object animation tracks")
    for tr in spec["tracks"]:
        require(isinstance(tr.get("object"),str) and tr["object"] and len(tr.get("keys",[]))>=2,"invalid animation track")
        keys=tr["keys"];times=[float(k["time"]) for k in keys]
        require(all(math.isfinite(t) and 0<=t<=seconds for t in times) and times==sorted(set(times)),"invalid key times")
        for k in keys:
            for field in ("location","rotation_euler","scale"):
                if field in k:require(len(k[field])==3 and all(math.isfinite(float(x)) for x in k[field]),"invalid vector")
    require(any(any(a.get(f)!=b.get(f) and f in a and f in b for f in ("location","rotation_euler","scale")) for tr in spec["tracks"] for a,b in zip(tr["keys"],tr["keys"][1:])),"no transform changes")
def main():
    p=argparse.ArgumentParser();p.add_argument("episode");p.add_argument("--plates",required=True);p.add_argument("--gate1",required=True);p.add_argument("--storyboard-dir",required=True);p.add_argument("--gate2",required=True);p.add_argument("--beat",type=int,required=True);p.add_argument("--blend",required=True);p.add_argument("--keyframes",required=True);p.add_argument("--out",required=True)
    a=p.parse_args();e=json.loads(Path(a.episode).read_text());validate_motion(e)
    h=plan(e)["plan_sha256"];require(h==a.gate1,"Gate 1 missing")
    story=verify_storyboard(e,a.plates,a.storyboard_dir,a.gate2,h)
    shot=next((s for s in e["motion"]["shots"] if s["beat"]==a.beat),None);require(shot is not None,"beat not approved")
    b=e["beats"][a.beat-1];seconds=b["end"]-b["start"];spec=json.loads(Path(a.keyframes).read_text());validate_spec(spec,seconds)
    require(spec.get("storyboard_sha256")==story and spec.get("beat")==a.beat,"keyframes not bound to approved shot")
    blend=Path(a.blend).resolve();require(blend.is_file() and blend.suffix==".blend","original local Blender scene required")
    output=Path(a.out).resolve();require(not output.exists() and output.suffix==".mp4","new MP4 path required");output.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(["blender","--background","--disable-autoexec",str(blend),"--python",str(ROOT/"renderer/blender_keyframes.py"),"--",str(Path(a.keyframes).resolve()),str(output)],check=True)
    check_clip(output,seconds)
    print(json.dumps({"beat":a.beat,"path":str(output),"sha256":digest(output),"subject_motion_review":"pending","technical_alignment_review":"pending","style_continuity_review":"pending","publish_allowed":False}))
if __name__=="__main__":main()
