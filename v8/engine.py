"""V8 offline production router. No billing, API clients or publishing operations."""
import argparse, ctypes, hashlib, importlib.util, json, math, os, platform, shutil, subprocess, sys, tempfile
from pathlib import Path
from factory.motion import check_clip
from factory.orchestrate import plan, verify_storyboard
from factory.pipeline import digest
from factory.production import direction, QUALITY
from factory.quality import audio_diagnostics
from v8.scene import DEFAULT, validate

ROOT=Path(__file__).resolve().parents[1]
POLICY={"budget_inr":0,"allow_paid_services":False,"allow_credit_purchases":False,"publish_allowed":False}
ENGINES={"flat2d":"artist_animation","godot":"artist_animation","three":"artist_animation","blender":"blender","ltx":"authorized_video_provider"}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def read(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def write(p,d):Path(p).write_text(json.dumps(d,indent=2)+"\n",encoding="utf-8")
def fingerprint(d):return hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def ram_gib():
    try:
        if platform.system()=="Windows":
            class Memory(ctypes.Structure):
                _fields_=[("length",ctypes.c_ulong),("load",ctypes.c_ulong)]+[(n,ctypes.c_ulonglong) for n in ("total","available","page","page_avail","virtual","virtual_avail","extended")]
            m=Memory();m.length=ctypes.sizeof(m)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):return round(m.total/2**30,2)
        return round(os.sysconf("SC_PAGE_SIZE")*os.sysconf("SC_PHYS_PAGES")/2**30,2)
    except (AttributeError,ValueError,OSError):return None
def inventory():
    bins={name:shutil.which(name) for name in ("ffmpeg","ffprobe","blender","godot","node","nvidia-smi")}
    vram=0
    if bins["nvidia-smi"]:
        try:
            out=subprocess.check_output([bins["nvidia-smi"],"--query-gpu=memory.total","--format=csv,noheader,nounits"],text=True,timeout=5)
            vram=max(int(x) for x in out.splitlines())/1024
        except (ValueError,subprocess.SubprocessError):pass
    return {"ram_gib":ram_gib(),"cpu_threads":os.cpu_count(),"cuda_vram_gib":vram,"executables":bins,
            "desktop":platform.system()=="Windows" or bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")),
            "three_dependencies":all((ROOT/"v8"/"node_modules"/x).is_dir() for x in ("three","playwright")),
            "pillow":importlib.util.find_spec("PIL") is not None}
def recommend(h,style="auto"):
    if not all(h["executables"].get(x) for x in ("ffmpeg","ffprobe")):return None
    b=h["executables"];low=(h.get("ram_gib") or 0)<12 or h.get("cuda_vram_gib",0)<4
    if style=="ai":return "ltx" if h.get("cuda_vram_gib",0)>=11 else None
    if style=="3d":
        if b.get("blender"):return "blender"
        if b.get("godot") and h.get("desktop"):return "godot"
        if b.get("node") and h.get("three_dependencies"):return "three"
        return None
    if style=="2d" or low:return "flat2d" if h.get("pillow") else None
    return recommend(h,"3d") or ("flat2d" if h.get("pillow") else None)
def run(cmd,**kw):
    return subprocess.run([str(x) for x in cmd],check=True,timeout=3600,**kw)
def render(engine,s,out):
    validate(s);out=Path(out).resolve()
    need(engine in ENGINES and engine!="ltx","LTX uses the existing pinned zero_cost runner")
    need(out.suffix==".mp4" and not out.exists(),"new MP4 output required")
    out.parent.mkdir(parents=True,exist_ok=True)
    h=inventory();b=h["executables"]
    need(b["ffmpeg"] and b["ffprobe"],"FFmpeg/ffprobe required")
    with tempfile.TemporaryDirectory(prefix="v8-",dir=out.parent) as d:
        tmp=Path(d);spec=tmp/"spec.json";write(spec,s)
        count=math.ceil(s["duration"]*s["fps"])
        if engine=="flat2d":
            from v8.flat import frame
            for i in range(count):frame(s,i/max(1,count-1)).save(tmp/f"frame-{i:06}.png")
        elif engine=="blender":
            need(b["blender"],"Blender missing")
            run([b["blender"],"--background","--disable-autoexec","--python-exit-code","1","--python",ROOT/"v8/blender_scene.py","--",spec,tmp],stdout=subprocess.DEVNULL)
        elif engine=="three":
            need(b["node"] and h["three_dependencies"],"install pinned local Three.js/Playwright dependencies first")
            run([b["node"],ROOT/"v8/three_scene.mjs",spec,tmp])
        elif engine=="godot":
            need(b["godot"] and h["desktop"],"Godot movie capture requires desktop graphics")
            shutil.copyfile(ROOT/"v8/godot_scene.gd",tmp/"scene.gd")
            (tmp/"project.godot").write_text(f'config_version=5\n[application]\nconfig/name="V8 local"\n[display]\nwindow/size/viewport_width={s["width"]}\nwindow/size/viewport_height={s["height"]}\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
            run([b["godot"],"--path",tmp,"--script","res://scene.gd","--write-movie",tmp/"movie.avi","--fixed-fps",s["fps"],"--quit-after",count,"--disable-vsync","--",spec])
        dest=tmp/"clip.mp4"
        if engine=="godot":source=["-i",tmp/"movie.avi"]
        else:
            need(len(list(tmp.glob("frame-*.png")))==count,"renderer did not produce exact frame count")
            source=["-framerate",s["fps"],"-i",tmp/"frame-%06d.png"]
        run([b["ffmpeg"],"-v","error",*source,"-an","-vf",f'scale={s["width"]}:{s["height"]},fps=30',"-c:v","libx264","-threads","2","-pix_fmt","yuv420p","-crf","20","-t",s["duration"],dest])
        check_clip(dest,s["duration"]);run([b["ffmpeg"],"-v","error","-i",dest,"-f","null","-"])
        dest.replace(out)
    return {"engine":engine,"sha256":digest(out),"path":str(out),"seconds":s["duration"],"technical_motion_check":"pass","decode_check":"pass",**POLICY}
def gated(a):
    e=read(a.episode);p=plan(e);need(a.gate1==p["plan_sha256"],"Gate 1 missing")
    story=verify_storyboard(e,a.plates,a.storyboard_dir,a.gate2,a.gate1)
    return e,story
def packet(e,story,plan_sha,beat,engine,spec):
    validate(spec);d=direction(e,beat)
    need(engine in ENGINES and engine!="ltx" and ENGINES[engine]==d["shot"]["route"],"route conflicts with approved production; re-plan")
    b=e["beats"][beat-1];need(abs(b["end"]-b["start"]-spec["duration"])<.001,"scene duration differs from approved beat")
    worker_files=["engine.py","scene.py",{"flat2d":"flat.py","godot":"godot_scene.gd","three":"three_scene.mjs","blender":"blender_scene.py"}[engine]]
    return {"plan_sha256":plan_sha,"storyboard_sha256":story,"beat":beat,"engine":engine,"scene":spec,
      "worker_hashes":{f:digest(ROOT/"v8"/f) for f in worker_files},"production_mode":d["mode"],"approved_route":d["shot"]["route"],**POLICY}
def shot(a):
    e,story=gated(a);spec=read(a.spec);p=packet(e,story,a.gate1,a.beat,a.engine,spec);h=fingerprint(p)
    if not a.scene_approval:return {**p,"scene_approval_sha256":h,"status":"awaiting_explicit_scene_approval"}
    need(h==a.scene_approval,"scene approval stale or missing")
    need(a.out,"render needs output")
    side=Path(a.out).with_suffix(".review.json");need(not side.exists(),"existing review receipt")
    receipt=render(a.engine,spec,a.out)
    receipt.update(beat=a.beat,plan_sha256=a.gate1,storyboard_sha256=story,scene_approval_sha256=h,production_mode=p["production_mode"],
      route=p["approved_route"],producer=f"local V8 {a.engine}",subject_motion_review="pending",technical_alignment_review="pending",
      style_continuity_review="pending",quality_reviews={k:"pending" for k in QUALITY},quality_notes="")
    write(side,receipt);return receipt
def narrate(a):
    e,story=gated(a);need(a.reference_consent=="yes","explicit reference permission required")
    out=Path(a.out).resolve();need(not out.exists() and not out.with_suffix(".review.json").exists(),"new voice output required")
    env={**os.environ,"HF_HUB_OFFLINE":"1","TRANSFORMERS_OFFLINE":"1","HF_DATASETS_OFFLINE":"1","HF_HUB_DISABLE_TELEMETRY":"1"}
    run([a.python,"-m","zero_cost.narrate_nano","--episode",Path(a.episode).resolve(),"--reference",Path(a.reference).resolve(),"--source",Path(a.source).resolve(),"--out",out,"--reference-start",a.reference_start],cwd=ROOT,env=env)
    side=out.with_suffix(".review.json");m=read(side);m.update(plan_sha256=a.gate1,storyboard_sha256=story,voice_sha256=digest(out),casting_listening_review="pending",reviewer=None,**POLICY)
    m["audio_diagnostics"]=audio_diagnostics(out,e["duration"]);write(side,m);return m
def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("doctor");a.add_argument("--style",choices=["auto","2d","3d","ai"],default="auto")
    a=sub.add_parser("smoke");a.add_argument("--engine",choices=list(ENGINES)[:-1],default="flat2d");a.add_argument("--out",required=True);a.add_argument("--full",action="store_true")
    def gate(a):
        for x in ("episode","plates","gate1","storyboard-dir","gate2"):a.add_argument("--"+x,required=True)
    a=sub.add_parser("shot");gate(a);a.add_argument("--beat",type=int,required=True);a.add_argument("--engine",choices=list(ENGINES)[:-1],required=True);a.add_argument("--spec",required=True);a.add_argument("--scene-approval");a.add_argument("--out")
    a=sub.add_parser("narrate");gate(a)
    for x in ("reference","source","out"):a.add_argument("--"+x,required=True)
    a.add_argument("--python",default=sys.executable);a.add_argument("--reference-consent",choices=["yes"],required=True);a.add_argument("--reference-start",type=float,default=0)
    a=p.parse_args()
    if a.cmd=="doctor":
        h=inventory();result={**h,"recommended_engine":recommend(h,a.style),**POLICY}
    elif a.cmd=="smoke":
        s=DEFAULT.copy()
        if not a.full:s.update(duration=1,width=180,height=320,fps=12)
        result={**render(a.engine,s,a.out),"status":"synthetic_original_test_only_not_episode","human_review":"pending"}
    elif a.cmd=="shot":result=shot(a)
    else:result=narrate(a)
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
