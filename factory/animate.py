"""Gated local Blender worker for artist-prepared original scenes."""
import argparse, json, subprocess, math
from pathlib import Path
from factory.orchestrate import plan, verify_storyboard, require, ROOT
from factory.motion import validate_motion, check_clip
from factory.production import direction, QUALITY
from factory.pipeline import digest

FIELDS = {"object": {"location": 3, "rotation_euler": 3, "scale": 3},
          "bone": {"location": 3, "rotation_euler": 3, "scale": 3},
          "shape_key": {"value": 1}, "camera": {"location": 3, "rotation_euler": 3, "lens": 1},
          "light": {"location": 3, "rotation_euler": 3, "energy": 1}}

def number(x):
    return type(x) in (int, float) and math.isfinite(x)

def validate_spec(spec, seconds, production=None):
    require(number(spec.get("duration")) and abs(spec["duration"]-seconds)<.001,"keyframes duration mismatch")
    tracks=spec.get("tracks")
    require(isinstance(tracks,list) and bool(tracks),"no animation tracks")
    moved=set(); targets=set()
    for tr in tracks:
        kind=tr.get("kind","object")
        require(kind in FIELDS and isinstance(tr.get("object"),str) and tr["object"].strip(),"invalid animation track")
        sub=tr.get("target","")
        require(isinstance(sub,str) and (bool(sub.strip()) if kind in {"bone","shape_key"} else not sub),"invalid subtarget")
        target=(kind,tr["object"],sub)
        require(target not in targets,"duplicate track");targets.add(target)
        require(tr.get("interpolation","BEZIER") in {"BEZIER","LINEAR","CONSTANT"},"invalid interpolation")
        keys=tr.get("keys",[])
        require(isinstance(keys,list) and len(keys)>=2,"at least two keys required")
        times=[k.get("time") for k in keys]
        require(all(number(t) and 0<=t<=seconds for t in times) and times==sorted(set(times)),"invalid key times")
        require(len(set(min(math.ceil(seconds*30),1+round(t*30)) for t in times))==len(times),"keyframes collide at 30 fps")
        fields=set(keys[0])-{"time"}
        require(bool(fields) and fields<=FIELDS[kind].keys(),"unknown key field")
        for k in keys:
            require(set(k)-{"time"}==fields,"inconsistent keyframe fields")
            for f in fields:
                v=k[f];dim=FIELDS[kind][f]
                require(number(v) if dim==1 else isinstance(v,list) and len(v)==dim and all(number(x) for x in v),"invalid key value")
                if f=="lens":require(12<=v<=200,"invalid lens")
                if f=="energy":require(v>=0,"negative light energy")
                if f=="scale":require(all(x>0 for x in v),"nonpositive scale")
                if f=="value":require(0<=v<=1,"shape key value outside 0..1")
        if any(any(a[f]!=b[f] for f in fields) for a,b in zip(keys,keys[1:])):
            moved.add(kind)
    require(bool(moved & {"object","bone","shape_key"}),"no independent subject animation")
    materials=spec.get("toon_materials",[])
    require(isinstance(materials,list),"invalid toon materials")
    names=set()
    for m in materials:
        name=m.get("name");colors=m.get("colors")
        require(isinstance(name,str) and name.strip() and name not in names,"duplicate or missing toon material")
        names.add(name)
        require(isinstance(colors,list) and 2<=len(colors)<=4 and
                all(isinstance(c,list) and len(c)==3 and all(number(x) and 0<=x<=1 for x in c) for c in colors),"invalid toon palette")
    if production:
        require(spec.get("production_mode")==production["mode"],"keyframe production mode mismatch")
        require(production["shot"]["route"]=="blender","approved route is not local Blender")
        if production["shot"]["performance"]=="character":
            require(bool(moved & {"bone","shape_key"}),"character shot requires animated rig or expression")
        if materials:require(production["mode"]!="cinematic_realism","toon conversion conflicts with realism")
    return True

def main():
    p=argparse.ArgumentParser()
    p.add_argument("episode");p.add_argument("--plates",required=True);p.add_argument("--gate1",required=True)
    p.add_argument("--storyboard-dir",required=True);p.add_argument("--gate2",required=True)
    p.add_argument("--beat",type=int,required=True);p.add_argument("--blend",required=True)
    p.add_argument("--keyframes",required=True);p.add_argument("--out",required=True)
    a=p.parse_args();e=json.loads(Path(a.episode).read_text());validate_motion(e)
    h=plan(e)["plan_sha256"];require(h==a.gate1,"Gate 1 missing")
    story=verify_storyboard(e,a.plates,a.storyboard_dir,a.gate2,h)
    require(e.get("production"),"v7 production plan required")
    shot=next((s for s in e["motion"]["shots"] if s["beat"]==a.beat),None)
    require(shot is not None,"beat not approved")
    d=direction(e,a.beat)
    b=e["beats"][a.beat-1];seconds=b["end"]-b["start"];spec=json.loads(Path(a.keyframes).read_text())
    validate_spec(spec,seconds,d)
    require(spec.get("storyboard_sha256")==story and spec.get("beat")==a.beat,"keyframes not bound to approved shot")
    blend=Path(a.blend).resolve();require(blend.is_file() and blend.suffix==".blend","original local Blender scene required")
    output=Path(a.out).resolve();require(not output.exists() and output.suffix==".mp4","new MP4 path required")
    output.parent.mkdir(parents=True,exist_ok=True)
    temp=output.with_name(output.stem+".part.mp4")
    require(not temp.exists(),"stale partial clip exists")
    try:
        subprocess.run(["blender","--background","--disable-autoexec",str(blend),"--python-exit-code","1",
            "--python",str(ROOT/"renderer/blender_keyframes.py"),"--",str(Path(a.keyframes).resolve()),str(temp)],check=True)
        check_clip(temp,seconds);temp.replace(output)
    finally:
        temp.unlink(missing_ok=True)
    print(json.dumps({"beat":a.beat,"path":str(output),"sha256":digest(output),
        "production_mode":d["mode"],"route":"blender","producer":"local Blender",
        "subject_motion_review":"pending","technical_alignment_review":"pending","style_continuity_review":"pending",
        "quality_reviews":{k:"pending" for k in QUALITY},"quality_notes":"",
        "scene_sha256":digest(blend),"keyframes_sha256":digest(a.keyframes),"publish_allowed":False}))
if __name__=="__main__":main()
