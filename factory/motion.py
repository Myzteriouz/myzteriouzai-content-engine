"""Motion contracts. No provider invocation, self-approval or still-pan fallback."""
import hashlib,json,subprocess
from pathlib import Path
from PIL import Image
import numpy as np
from factory.pipeline import digest
from factory.styles import validate_shot_styles,styled_prompt
from factory.production import validate_production,production_prompt,direction,verify_quality
WORLDS={"nature","real_world","future_2090","cosmic","mythic_fantasy","surreal","direct_technology"}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def narrative_indices(e):return [i for i,b in enumerate(e["beats"],1) if b["plate"]!=3]
def validate_world(w,mode="technical"):
    need(w.get("kind") in WORLDS,"unknown world")
    for k in ("setting","technical_mechanism","continuity","fiction_label"):
        need(isinstance(w.get(k),str) and bool(w[k].strip()),"world missing "+k)
    if w["kind"]=="future_2090":need(w["fiction_label"]=="IMAGINED 2090","future must be labeled")
    if w["kind"] in {"mythic_fantasy","surreal"}:need(w["fiction_label"] in ({"FICTIONAL ANALOGY","FICTIONAL STORY"} if mode=="fiction" else {"FICTIONAL ANALOGY"}),"fantasy must be labeled")
    if w["kind"]=="cosmic":need(w["fiction_label"] in ({"FICTIONAL ANALOGY","FICTIONAL STORY"} if mode=="fiction" else {"FICTIONAL ANALOGY","ILLUSTRATIVE VISUALIZATION"}),"cosmic framing required")
def validate_motion(e):
    validate_world(e["world"],e.get("mode","technical"))
    validate_shot_styles(e)
    expected=narrative_indices(e);shots=e["motion"]["shots"]
    need([s.get("beat") for s in shots]==expected,"one motion shot per narrative beat required")
    for s in shots:
        b=e["beats"][s["beat"]-1]
        need(s.get("script")==b["caption"],"shot script mismatch")
        for k in ("subject","action","technical_link","start_pose","end_pose","camera","lighting","continuity","still_prompt","motion_prompt"):
            need(isinstance(s.get(k),str) and s[k].strip(),"shot missing "+k)
        need(s.get("motion_type") in {"translation","articulation","interaction","state_change","environment_response"},"subject motion required")
        need(s["start_pose"].strip()!=s["end_pose"].strip(),"identical motion poses")
    audit=e["alignment"];rows=audit.get("beats",[])
    need(audit.get("decision")=="pass" and [r.get("beat") for r in rows]==expected,"alignment review rejected or incomplete")
    need(all(r.get("decision")=="pass" and r.get("reason") for r in rows),"unrelated shot rejected")
    label=e["world"]["fiction_label"]
    if label in {"IMAGINED 2090","FICTIONAL ANALOGY","FICTIONAL STORY"}:need(label.lower() in e["caption"].lower(),"caption missing fictional framing")
    return True
def source_hash(e,source):
    p=Path(source)
    if not p.is_dir():
        need(not e.get("motion"),"v5 requires a separate still for each beat")
        return digest(p)
    result={}
    for i in narrative_indices(e):
        name=f"beat-{i:02d}.png";path=p/name
        with Image.open(path) as img:
            need(img.width>=180 and img.height>=320,"storyboard image too small")
            if e.get("production"):need(abs(img.width/img.height-9/16)<.03,"v7 reference must be portrait 9:16")
            img.verify()
        result[name]=digest(path)
    return hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()
def requests(e,plan_sha,story_sha):
    validate_motion(e)
    if e.get("production"):validate_production(e)
    return {"plan_sha256":plan_sha,"storyboard_sha256":story_sha,"requires":"gate2_explicit_approval","clips":[{**s,"motion_prompt":styled_prompt(s,"motion_prompt")+(production_prompt(e,s["beat"]) if e.get("production") else ""),"reference":f"beat-{s['beat']:02d}.png","duration":e["beats"][s["beat"]-1]["end"]-e["beats"][s["beat"]-1]["start"],"aspect_ratio":"9:16","audio":"none",**({"production":direction(e,s["beat"])} if e.get("production") else {})} for s in e["motion"]["shots"]],"publish_allowed":False}
def check_clip(path,seconds):
    p=Path(path);need(p.is_file() and p.suffix.lower()==".mp4","missing local motion MP4")
    data=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(p)]))
    v=next((s for s in data["streams"] if s["codec_type"]=="video"),None)
    need(v is not None and v["width"]>=180 and v["height"]>=320 and abs(v["width"]/v["height"]-9/16)<.03,"clip must be 9:16")
    need(float(data["format"]["duration"])>=seconds-.03,"clip shorter than beat")
    frames=[]
    for t in (0,seconds*.4,seconds*.8):
        raw=subprocess.check_output(["ffmpeg","-v","error","-ss",str(t),"-i",str(p),"-frames:v","1","-vf","scale=64:112","-f","rawvideo","-pix_fmt","rgb24","pipe:1"])
        need(len(raw)==64*112*3,"motion sample missing")
        frames.append(np.frombuffer(raw,dtype=np.uint8).astype(np.int16))
    need(max(float(np.abs(a-b).mean()) for a,b in zip(frames,frames[1:]))>=.8,"clip appears static")
def verify_clips(e,m,plan_sha,story_sha):
    need(m.get("plan_sha256")==plan_sha and m.get("storyboard_sha256")==story_sha,"motion manifest not bound to approved storyboard")
    need(m.get("human_motion_review")=="pass" and bool(m.get("reviewer")),"actual human motion review required")
    rows=m.get("clips",[])
    need([c.get("beat") for c in rows]==narrative_indices(e),"missing or extra motion clips")
    if e.get("production"):need(len({r.get("sha256") for r in rows})==len(rows),"duplicate motion clip across beats")
    for row in rows:
        need(row.get("subject_motion_review")=="pass" and row.get("technical_alignment_review")=="pass" and row.get("style_continuity_review")=="pass","motion and alignment review required")
        if e.get("production"):verify_quality(e,row)
        path=Path(row["path"]);need(path.is_file() and digest(path)==row["sha256"],"motion clip changed")
        b=e["beats"][row["beat"]-1];check_clip(path,b["end"]-b["start"])
    return {str(c["beat"]):str(Path(c["path"]).resolve()) for c in rows}
