"""Render original 9:16 editorial motion graphics from three AI-generated plates.
No external fetch, no publishing, no music. The supplied narration is required.
"""
import argparse, json, math, random, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import numpy as np

W,H,FPS=720,1280,30
GOLD=(255,202,116)
WHITE=(248,248,240)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
REG='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def f(size,bold=True): return ImageFont.truetype(FONT if bold else REG,size)
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def center(d,s,y,size,fill=WHITE,bold=True):
    d.text((W//2,y),s,font=f(size,bold),fill=fill,anchor='mt',stroke_width=1,stroke_fill=(9,12,14))
def wrap(d,s,size,width):
    result=[]; current=''
    for word in s.split():
        proposed=(current+' '+word).strip()
        if d.textlength(proposed,font=f(size))>width and current:
            result.append(current); current=word
        else: current=proposed
    return result+[current]
def label(d,s,x,y,fill=GOLD):
    font=f(21); tw=d.textlength(s,font=font); pad=11
    d.rounded_rectangle((x,y,x+tw+2*pad,y+42),radius=10,fill=(13,20,20,235),outline=fill,width=2)
    d.text((x+pad,y+9),s,font=font,fill=fill)
def line(d,points,progress,fill=GOLD):
    for i in range(len(points)-1):
        p,q=points[i:i+2]; u=max(0,min(1,progress*(len(points)-1)-i))
        if u: d.line([p,(p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u)],fill=fill,width=4)
def plate_frame(plate,t,idx):
    # Continuous camera drift through high-resolution source plates.
    z=1.03+0.08*(0.5+0.5*math.sin(t*.25+idx))
    scale=max(W/plate.width,H/plate.height)*z
    ww,hh=round(plate.width*scale),round(plate.height*scale)
    im=plate.resize((ww,hh),Image.Resampling.LANCZOS)
    x=int((ww-W)*(.5+.27*math.sin(t*.19+idx)))
    y=int((hh-H)*(.5+.20*math.cos(t*.22+idx)))
    return im.crop((x,y,x+W,y+H)).convert('RGBA')
def architecture(t,scene=None):
    im=Image.new('RGBA',(W,H),(9,20,22,255));d=ImageDraw.Draw(im)
    for x in range(0,W,42): d.line((x,0,x,H),fill=(20,37,38),width=1)
    for y in range(0,H,42): d.line((0,y,W,y),fill=(20,37,38),width=1)
    nodes=[('GOAL',(360,300)),('SEARCH',(135,515)),('BUILD',(360,515)),('VERIFY',(585,515)),('SHARED STATE',(360,755)),('RESULT',(360,910))]
    links=[((360,332),(360,395),(135,395),(135,477)),((360,332),(360,477)),((360,332),(360,395),(585,395),(585,477)),((135,553),(135,650),(360,650),(360,719)),((360,553),(360,719)),((585,553),(585,650),(360,650),(360,719)),((360,793),(360,873))]
    if scene and scene.get("diagram"):
        # Configurable technical graph for future episodes. Fixed safe slots,
        # semantic edges supplied by the scene director, not ant defaults.
        slots=[(360,300),(135,515),(360,515),(585,515),(360,755),(360,910)]
        diagram=scene["diagram"]
        node_map={n["id"]:slots[n["slot"]] for n in diagram["nodes"]}
        nodes=[(n["label"],node_map[n["id"]]) for n in diagram["nodes"]]
        links=[]
        for a,b in diagram["edges"]:
            x,y=node_map[a];xx,yy=node_map[b]
            if x==xx: links.append(((x,y+36 if yy>y else y-36),(xx,yy-36 if yy>y else yy+36)))
            elif y==yy: links.append(((x+102 if xx>x else x-102,y),(xx-102 if xx>x else xx+102,yy)))
            else: links.append(((x,y+36 if yy>y else y-36),(x,(y+yy)//2),(xx,(y+yy)//2),(xx,yy-36 if yy>y else yy+36)))
    for i,p in enumerate(links):
        pr=ease((t-18.6-i*.21)/1.1);line(d,p,pr,fill=(75,147,133))
        if pr>=.999:
            j=(t*.9+i*.19)%1*(len(p)-1); k=min(int(j),len(p)-2);q=j-k
            ax=p[k][0]+(p[k+1][0]-p[k][0])*q;ay=p[k][1]+(p[k+1][1]-p[k][1])*q
            d.ellipse((ax-5,ay-5,ax+5,ay+5),fill=GOLD)
    for i,(name,(x,y)) in enumerate(nodes):
        if t<18.6+i*.23: continue
        width=204 if name!='SHARED STATE' else 290
        c=GOLD if i==0 or i==5 else (111,213,184)
        d.rounded_rectangle((x-width//2,y-36,x+width//2,y+36),radius=15,fill=(18,40,41),outline=c,width=2)
        size=22
        while size>12 and d.textlength(name,font=f(size))>width-16:size-=1
        d.text((x,y),name,font=f(size),fill=c,anchor='mm')
    center(d,'Technical architecture' if scene else 'A possible agent workflow',850,20,(170,200,191),False)
    return im
def render_frame(plates,beats,t,scene=None,background=None,fiction_label=None,cinematic=False):
    beat=next((b for b in beats if b['start']<=t<b['end']),beats[-1]);idx=beat['plate']
    graph_t=18.6+(t-next((b['start'] for b in beats if b['plate']==3),t)) if scene else t
    im=architecture(graph_t,scene) if idx==3 else (ImageOps.fit(background,(W,H)).convert("RGBA") if background is not None else plate_frame(plates[idx],t,idx))
    if t < 2.0:
        # Retention rule: two-second near-black cold open. A readable hook
        # remains visible throughout; never waste two seconds on a blank screen.
        dark=Image.new('RGBA',(W,H),(0,5,7,255))
        reveal=.14+.23*ease(t/2.0)
        im=Image.blend(dark,im,reveal)
        d=ImageDraw.Draw(im)
        hook=wrap(d,beat['headline'].rstrip('.')+'.',49,640)
        for i,phrase in enumerate(hook):center(d,phrase,130+i*58,49,GOLD)
        q=beat.get('hook_question','' if cinematic else 'HOW DOES IT WORK?')
        for i,phrase in enumerate(wrap(d,q,32,640)):center(d,phrase,140+len(hook)*58+i*38,32,WHITE)
        for i,phrase in enumerate(wrap(d,beat['caption'],31,630)):center(d,phrase,1015+i*40,31)
        if fiction_label: center(d,fiction_label,930,20,GOLD)
        return im.convert('RGB')
    # Soft gradient only at text regions; body of the scene remains visible.
    overlay=Image.new('RGBA',(W,H));d=ImageDraw.Draw(overlay)
    for y in range(270):
        a=round(200*(1-y/270)**1.5);d.line((0,y,W,y),fill=(3,8,8,a))
    for y in range(970,H):
        a=round(220*((y-970)/(H-970))**.8);d.line((0,y,W,y),fill=(3,8,8,a))
    im=Image.alpha_composite(im,overlay);d=ImageDraw.Draw(im)
    # Atmospheric motes and live data-path animation are original motion layers.
    rng=random.Random(135)
    if idx!=3 and not cinematic:
        for _ in range(28):
            x=(rng.randrange(W)+t*rng.uniform(-8,8))%W; y=(rng.randrange(H)-t*rng.uniform(4,18))%H
            r=rng.choice([1,2,3]);d.ellipse((x-r,y-r,x+r,y+r),fill=(210,181,105,110))
    if idx==1 and not scene:
        points=[(530,275),(460,410),(330,530),(210,650),(340,810),(490,955)]
        line(d,points,ease((t-3.5)/3.3),(238,181,86))
        if t<7.2: label(d,'SCOUTS',365,300);label(d,'WORKERS',75,655)
        else:
            label(d,'PHEROMONE TRAIL',65,540)
            for i in range(8):
                u=((t*.48+i/8)%1)*(len(points)-1);k=min(int(u),len(points)-2);v=u-k
                a,b=points[k:k+2];x=a[0]+(b[0]-a[0])*v;y=a[1]+(b[1]-a[1])*v
                d.ellipse((x-5,y-5,x+5,y+5),fill=GOLD)
    if idx==2 and not scene:
        for i,(name,x,y) in enumerate([('SEARCH',88,350),('BUILD',365,560),('VERIFY',125,795)]):
            if t<14.8+i*.75:continue
            label(d,name,x,y,(122,230,188))
            d.line((x+50,y+43,x+65,y+87),fill=(122,230,188),width=2)
    if scene and idx in (1,2):
        for item in scene.get("overlays",[]):
            if item["plate"]!=idx or t<item["start"]:continue
            x=int(item["x"]*W);y=int(item["y"]*H)
            tw=d.textlength(item["label"],font=f(21))+22
            x=max(36,min(x,int(W-36-tw)))
            y=max(260,min(y,890))
            label(d,item["label"],x,y,(122,230,188))
    if fiction_label or not cinematic:center(d,fiction_label or 'MYZTERIOUZ AI',85,17,(211,221,197))
    if not cinematic or idx==3:
        for i,s in enumerate(wrap(d,beat['headline'],39,640)):center(d,s,132+i*45,39,GOLD)
    # Timed, readable phrase captions. No deliberately illegible save traps.
    caption=beat['caption']; lines=wrap(d,caption,34,600)
    top=1010
    for i,s in enumerate(lines):center(d,s,top+i*44,34)
    # Progress indicator; avoid placing essential text within bottom UI chrome.
    if not cinematic:
        d.rounded_rectangle((65,1167,655,1174),3,fill=(50,62,59))
        d.rounded_rectangle((65,1167,65+590*t/beats[-1]['end'],1174),3,fill=GOLD)
    return im.convert('RGB')
def transition_frame(current, previous, transition, elapsed):
    if transition=="dissolve" and previous is not None and elapsed<.3:
        return Image.blend(previous,current,ease(elapsed/.3))
    if transition=="color_reveal" and elapsed<.45:
        return Image.blend(ImageOps.grayscale(current).convert("RGB"),current,ease(elapsed/.45))
    return current

def load_plates(path):
    with Image.open(path) as source:
        source=source.convert("RGB");sw,sh=source.size
        if sw<18 or sh<2:raise ValueError("Invalid contact sheet")
        return [source.crop((round(i*sw/3)+2,0,round((i+1)*sw/3)-2,sh)) for i in range(3)]
def main():
    p=argparse.ArgumentParser();p.add_argument('--plates',required=True);p.add_argument('--voice',required=True);p.add_argument('--episode',default='factory/episode.json');p.add_argument('--output',required=True);p.add_argument('--preview',action='store_true');p.add_argument('--motion-clips');a=p.parse_args()
    episode=json.loads(Path(a.episode).read_text()); plates=load_plates(a.plates) if not Path(a.plates).is_dir() else None
    clips=json.loads(Path(a.motion_clips).read_text()) if a.motion_clips else {}
    if episode.get('motion') and not clips:raise ValueError('motion clips required; no still-pan fallback')
    fiction=episode.get('world',{}).get('fiction_label')
    fps=12 if a.preview else FPS;duration=episode['duration'];out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True)
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','pipe:0','-i',a.voice,'-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-threads','4','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-t',str(duration),'-movflags','+faststart',str(out)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    decoder=None;last=None;previous=None;last_bg=None
    cinematic=bool(episode.get('production'))
    transitions={s['beat']:s['transition'] for s in episode.get('motion',{}).get('shots',[])}
    try:
        for n in range(round(duration*fps)):
            t=n/fps
            i=next((j for j,b in enumerate(episode['beats'],1) if b['start']<=t<b['end']),len(episode['beats']))
            beat=episode['beats'][i-1];bg=None
            if i!=last:
                previous=last_bg
                if decoder:
                    decoder.stdout.close();decoder.terminate();decoder.wait();decoder=None
                if clips and beat['plate']!=3:
                    decoder=subprocess.Popen(['ffmpeg','-v','error','-i',clips[str(i)],'-vf',f'fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=subprocess.PIPE)
                last=i
            if decoder:
                raw=decoder.stdout.read(W*H*3)
                if len(raw)!=W*H*3:raise ValueError('motion clip ended early')
                bg=Image.frombytes('RGB',(W,H),raw)
                last_bg=bg
                if cinematic:bg=transition_frame(bg,previous,transitions.get(i,'cut'),t-beat['start'])
            proc.stdin.write(render_frame(plates,episode['beats'],t,episode.get('scene'),background=bg,fiction_label=fiction,cinematic=cinematic).tobytes())
    finally:
        if decoder:
            decoder.stdout.close();decoder.terminate();decoder.wait()
        proc.stdin.close()
    if proc.wait():raise RuntimeError('ffmpeg render failed')
if __name__=='__main__': main()
