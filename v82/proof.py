"""Original non-episode hybrid demo: render 3D, draw an ink accent, mix SFX, validate."""
import argparse, json, math, os, pathlib, random, shutil, subprocess, tempfile, time, wave
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps,ImageFilter
import numpy as np
from .director import POLICY, sha, require

FPS=12
SECONDS=10
def run(args,**kwargs):
    return subprocess.run([str(a) for a in args],check=True,timeout=3600,**kwargs)
def ink_accent(im,t):
    """A short, frame-dependent abstract brush-stroke treatment at the cut."""
    if not 3.68<t<4.34:return im
    w,h=im.size; intensity=max(0,1-abs(t-4.01)/.34)
    # Inky silhouettes, off-white paper and controlled turquoise accent.
    gray=ImageOps.grayscale(im).point(lambda x: min(255,max(0,int((x-65)*2.6))))
    paper=ImageOps.colorize(gray,"#152629","#e9dfc9")
    base=Image.blend(im,paper,min(.95,intensity*1.4))
    overlay=Image.new("RGBA",(w,h));d=ImageDraw.Draw(overlay)
    rng=random.Random(58)
    phase=(t-3.68)/.66
    for k in range(11):
        x=-w*.55+phase*w*1.65; y=h*(.34+k*.028)+rng.uniform(-.05,.05)*h
        pts=[(x+j*w*.045,y-.1*j*h/13+math.sin(j*.6+k)*h*.016) for j in range(18)]
        d.line(pts,fill=(16,27,29,int(190*intensity)),width=max(1,int(w*(.009+k*.001))))
    for k in range(4):
        d.arc((-.38*w+phase*w,-.18*h,.96*w+phase*w, .77*h),204+k*4,290+k*7,
              fill=(30,180,180,int(230*intensity)),width=max(1,int(.009*w)))
    return Image.alpha_composite(base.convert("RGBA"),overlay).convert("RGB")
def make_sfx(path,seconds=SECONDS):
    """Original non-musical sound effects: filtered air, mechanical swishes, contact."""
    rate=48000;count=round(seconds*rate);rng=np.random.default_rng(29)
    t=np.arange(count)/rate;noise=rng.normal(0,1,count)
    # Moving-average filtered noise is unpitched air/rumble, not a musical bed.
    kernel=np.ones(65)/65;low=np.convolve(noise,kernel,mode="same")
    s=(.24*low+.008*noise)*np.minimum(t*2,1)*np.minimum((seconds-t)*2,1)
    for when,dur,amp in [(.7,.7,.14),(3.73,.46,.24),(6.98,.33,.18),(8.6,.65,.13)]:
        window=np.clip(1-np.abs(t-(when+dur/2))/(dur/2),0,1)**2
        s+=amp*(low*.65+noise*.055)*window
    # Short non-pitched mechanical contact.
    for when in (4.02,7.04):
        s+=.20*noise*np.where(t>=when,np.exp(-np.maximum(t-when,0)*45),0)
    s=np.clip(s,-.85,.85)
    pcm=(s*32767).astype("<i2")
    with wave.open(str(path),"wb") as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes(pcm.tobytes())
def meta(path):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)]))
def review(path,native,source_fps):
    info=meta(path);v=next(s for s in info["streams"] if s["codec_type"]=="video");a=next(s for s in info["streams"] if s["codec_type"]=="audio")
    require(v["width"]*16==v["height"]*9,"not portrait")
    require(abs(float(info["format"]["duration"])-SECONDS)<.08,"duration mismatch")
    require(v["r_frame_rate"]=="30/1","wrong export fps")
    require(a["codec_name"]=="aac","audio absent")
    run(["ffmpeg","-v","error","-i",path,"-f","null","-"])
    sampled=[]
    for t in (.3,1.7,3.1,4.55,5.6,7.5,9.2):
        raw=subprocess.check_output(["ffmpeg","-v","error","-ss",str(t),"-i",str(path),"-frames:v","1","-vf","scale=72:128","-f","rawvideo","-pix_fmt","rgb24","pipe:1"])
        require(len(raw)==72*128*3,"missing motion sample")
        sampled.append(np.frombuffer(raw,dtype=np.uint8).astype(np.int16))
    diffs=[round(float(np.mean(np.abs(a-b))),3) for a,b in zip(sampled,sampled[1:])]
    require(max(diffs)>.8,"appears static")
    # Within-shot movement in each of the three shot families.
    require(all(max(diffs[i:j])>.8 for i,j in ((0,2),(3,4),(5,6))),"static shot segment")
    volume=subprocess.run(["ffmpeg","-hide_banner","-i",str(path),"-af","volumedetect","-vn","-f","null","-"],capture_output=True,text=True,check=True).stderr
    import re
    peak=re.search(r"max_volume:\s*(-?[0-9.]+) dB",volume)
    mean=re.search(r"mean_volume:\s*(-?[0-9.]+) dB",volume)
    require(peak and mean and -50<float(peak.group(1))<0,"missing or clipped SFX")
    return dict(native_resolution=list(native),source_fps=source_fps,encoded_resolution=[v["width"],v["height"]],encoded_fps=30,
         duration=float(info["format"]["duration"]),video_sha256=sha(path),motion_sample_diffs=diffs,
         full_decode="pass",audio_peak_db=float(peak.group(1)),audio_mean_db=float(mean.group(1)),
         audio="original non-musical SFX; no narration",human_review="pending",
         status="original_proof_only_not_episode",**POLICY)
def compose(frames,out,fps=FPS,output_height=1280):
    frames=Path(frames);out=Path(out).resolve()
    require(not out.exists() and out.suffix==".mp4","new MP4 required")
    require(output_height%32==0,"height must be a multiple of 32")
    images=sorted(frames.glob("frame-*.png"))
    require(len(images)==SECONDS*fps,"not exact frame count")
    require([p.name for p in images]==[f"frame-{i:05d}.png" for i in range(SECONDS*fps)],"missing frame index")
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        tmp=Path(tmp); native=None
        for i,p in enumerate(images):
            with Image.open(p) as source:
                im=source.convert("RGB")
                if native is None:native=im.size
                require(im.size==native and native[0]*16==native[1]*9,"inconsistent native frames")
                ink_accent(im,i/fps).save(tmp/f"frame-{i:05d}.png")
        make_sfx(tmp/"effects.wav")
        width=output_height*9//16
        dest=tmp/"proof.mp4"
        run(["ffmpeg","-v","error","-framerate",fps,"-i",tmp/"frame-%05d.png","-i",tmp/"effects.wav",
          "-vf",f"nlmeans=s=7:p=5:r=9,hqdn3d=3:2:3:2,eq=contrast=1.06:saturation=1.07,scale={width}:{output_height}:flags=lanczos,fps=30",
          "-c:v","libx264","-threads","2","-preset","fast","-crf",19,"-pix_fmt","yuv420p",
          "-c:a","aac","-b:a","128k","-movflags","+faststart","-t",SECONDS,dest])
        receipt=review(dest,native,fps);dest.replace(out)
    return receipt
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--out",required=True)
    p.add_argument("--frames",help="compose already-rendered proof frames")
    p.add_argument("--native-height",type=int,default=480);p.add_argument("--threads",type=int,default=2)
    p.add_argument("--samples",type=int,default=8);p.add_argument("--output-height",type=int,default=1280)
    a=p.parse_args();out=Path(a.out).resolve();receipt=out.with_suffix(".review.json")
    require(not receipt.exists() and not out.exists(),"new output and receipt required")
    start=time.monotonic()
    if a.frames:
        result=compose(a.frames,out,output_height=a.output_height)
        result["source"]="existing local original proof frame sequence"
    else:
        require(a.native_height in (320,480,640,960),"unsupported native profile")
        require(1<=a.threads<=8 and 1<=a.samples<=64,"resource limit")
        out.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
            # Small process ranges release renderer memory on constrained hosts.
            for start_frame in range(0,SECONDS*FPS,10):
                env={**os.environ,"V82_ENGINE":"CYCLES","V82_THREADS":str(a.threads),
                     "V82_SAMPLES":str(a.samples),"V82_START_FRAME":str(start_frame),
                     "V82_MAX_FRAMES":str(min(start_frame+10,SECONDS*FPS))}
                run(["blender","-b","--disable-autoexec","-t",a.threads,"--python-exit-code","1","--python",
                     Path(__file__).with_name("blender_worker.py"),"--",tmp,a.native_height*9//16,a.native_height,FPS],env=env)
            result=compose(tmp,out,output_height=a.output_height)
            result["render_profile"]={"threads":a.threads,"samples":a.samples,"bounded_chunk_frames":10}
        result["source"]="native Blender geometry and Pillow procedural ink"
    result["elapsed_seconds"]=round(time.monotonic()-start,2)
    with receipt.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2);f.write("\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
