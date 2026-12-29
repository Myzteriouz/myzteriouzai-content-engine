#!/usr/bin/env python3
"""Render first-five @myzteriouzai reel drafts: 1080x1920, 30s, silent, burned captions."""
import os, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser("~/workspace/myzteriouzai")
OUT = os.path.join(BASE, "drafts"); FRAMES = os.path.join(BASE, "drafts", "frames")
os.makedirs(FRAMES, exist_ok=True)
W, H = 1080, 1920
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

REELS = [
 dict(n=1, topic=1, accent=(56,189,248), title="Production-Grade\nAI Agent",
      hook="Your AI agent is just a chatbot with tools.\nProduction looks like THIS.",
      boxes=["USER","PLANNER\n(makes the plan)","TOOLS\n(limited access)","CHECKER\n(verifies result)","HUMAN GATE\n(approval)","DONE ✓"],
      side="Side rails: Memory • Budget • Logs",
      take="Production agent =\nmodel + guardrails + proof.",
      cta="Full breakdown: ankitmistri.com\nFollow @myzteriouzai — I teach\nyou how to build these."),
 dict(n=2, topic=11, accent=(167,139,250), title="Agent Learns\nFrom Failure",
      hook="My agent failed.\nThen it got smarter —\nwithout retraining.",
      boxes=["FAIL ✗","LOG IT\n(what happened)","ROOT CAUSE","NEW RULE /\nSKILL","TEST AGAIN","PASS ✓"],
      side="Model unchanged. System learned.",
      take="Every failure becomes a rule.\nThat's the learning loop.",
      cta="More lessons: ankitmistri.com\nFollow @myzteriouzai"),
 dict(n=3, topic=17, accent=(251,191,36), title="Tool Success\n≠ Task Done",
      hook="Tool said SUCCESS.\nTask still failed.\nHere's why.",
      boxes=["TOOL CALL ✓","Wrong record?","Duplicated?","Partial result?","VERIFY\nOUTCOME","ONLY THEN:\nDONE"],
      side="API answered ≠ user got result.",
      take="Verify the outcome,\nnot the response.",
      cta="Reliability series: ankitmistri.com\nFollow @myzteriouzai"),
 dict(n=4, topic=28, accent=(52,211,153), title="RAG vs\nAgentic RAG",
      hook="RAG looks up once.\nAgentic RAG investigates.",
      boxes=["RAG: Search once → Answer","AGENTIC: Plan searches","Check sources","Weak? Search again","Answer + citations ✓"],
      side="RAG = AI looks up your docs\nbefore answering.",
      take="One lookup vs an investigation.\nChoose by risk.",
      cta="Visual guide: ankitmistri.com\nFollow @myzteriouzai"),
 dict(n=5, topic=38, accent=(248,113,113), title="Confidence\nIsn't Proof",
      hook="The AI was 98% confident.\nIt was wrong.",
      boxes=["Confidence: 98%","Reality: ✗ WRONG","Proof = passing test","Proof = real source","Proof = independent check"],
      side="Confidence = model grading\nits own homework.",
      take="Confidence is a feeling.\nProof is a check.",
      cta="Trust series: ankitmistri.com\nFollow @myzteriouzai"),
]

def font(sz, bold=True): return ImageFont.truetype(BOLD if bold else REG, sz)
def wrap(draw, text, f, maxw):
    lines=[]
    for para in text.split("\n"):
        cur=""
        for w in para.split():
            t=(cur+" "+w).strip()
            if draw.textlength(t, font=f) <= maxw: cur=t
            else: lines.append(cur); cur=w
        lines.append(cur)
    return lines
def center(draw, text, y, f, fill, maxw=940, lh=1.18):
    for line in wrap(draw, text, f, maxw):
        w=draw.textlength(line, font=f); draw.text(((W-w)/2, y), line, font=f, fill=fill)
        y += int(f.size*lh)
    return y

def frame(reel, scene, reveal):
    img = Image.new("RGB",(W,H),(10,12,24)); d = ImageDraw.Draw(img)
    # gradient-ish bands
    for i in range(H):
        t=i/H; d.line([(0,i),(W,i)], fill=(int(10+18*t),int(12+10*t),int(24+38*t)))
    acc=reel["accent"]
    d.rounded_rectangle([60,70,1020,150],40,fill=acc)
    center(d, f"@myzteriouzai  •  #{reel['topic']} of 50", 92, font(40), (8,10,20))
    center(d, reel["title"], 210, font(84), (255,255,255))
    if scene==0:
        center(d, reel["hook"], 760, font(62), acc)
        center(d, "Watch the diagram →", 1250, font(44,False), (200,210,230))
    elif scene==1:
        boxes=reel["boxes"][:reveal]
        bh=170 if len(reel["boxes"])<=5 else 128
        y=520
        for i,b in enumerate(boxes):
            d.rounded_rectangle([140,y,940,y+bh],36,outline=acc,width=6,fill=(18,24,48))
            lines=b.split("\n"); ty=y+bh/2-len(lines)*34
            for ln in lines:
                f=font(46); w=d.textlength(ln,font=f); d.text(((W-w)/2,ty),ln,font=f,fill=(255,255,255)); ty+=62
            y+=bh
            if i < len(boxes)-1:
                d.polygon([(W/2-26,y+4),(W/2+26,y+4),(W/2,y+44)],fill=acc); y+=52
        center(d, reel["side"], min(y+30,1620), font(42,False), (190,200,220))
    elif scene==2:
        center(d, "TAKEAWAY", 650, font(48), acc)
        center(d, reel["take"], 800, font(72), (255,255,255))
    else:
        center(d, reel["cta"], 800, font(58), (255,255,255))
        d.rounded_rectangle([240,1250,840,1380],50,fill=acc)
        center(d, "SAVE THIS  •  FOLLOW", 1292, font(44), (8,10,20))
    center(d, "Draft — approve before posting", 1790, font(34,False), (140,150,175))
    return img

for reel in REELS:
    scenes=[(0,0,5),(1,2,4),(1,4,4),(1,len(reel["boxes"]),6),(2,0,6),(3,0,5)]  # 30s
    listfile=os.path.join(FRAMES,f"reel{reel['n']:02d}.txt"); entries=[]
    for si,(scene,reveal,dur) in enumerate(scenes):
        p=os.path.join(FRAMES,f"reel{reel['n']:02d}-s{si}.png")
        frame(reel,scene,reveal).save(p)
        entries.append(f"file '{p}'\nduration {dur}")
    entries.append(f"file '{os.path.join(FRAMES, f'reel{reel[chr(110)]:02d}-s{len(scenes)-1}.png')}'")
    open(listfile,"w").write("\n".join(entries)+"\n")
    out=os.path.join(OUT,f"reel-{reel['n']:02d}-topic-{reel['topic']:02d}.mp4")
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",listfile,
                    "-vf","fps=30,format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","23","-t","30","-movflags","+faststart",out],
                   check=True, capture_output=True)
    print(out)
print("done")
