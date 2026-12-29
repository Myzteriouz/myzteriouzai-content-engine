"""CPU-only frame renderer; articulated cutout animation, not plate movement."""
from PIL import Image, ImageDraw
import math, random
from v8.scene import state, PALETTES

def frame(s,t):
    w,h=s["width"],s["height"]; q=w/360
    bg,glow,cloth=PALETTES[s["palette"]]; a=state(t)
    im=Image.new("RGB",(w,h),bg); d=ImageDraw.Draw(im)
    def line(points,fill,width=1):d.line([(int(x*q),int(y*q)) for x,y in points],fill=fill,width=max(1,int(width*q)))
    def ellipse(x,y,rx,ry,fill=None,outline=None,width=1):
        d.ellipse(tuple(int(v*q) for v in (x-rx,y-ry,x+rx,y+ry)),fill=fill,outline=outline,width=max(1,int(width*q)))
    def poly(points,fill):d.polygon([(int(x*q),int(y*q)) for x,y in points],fill=fill)
    rng=random.Random(27)
    for _ in range(85):
        x,y=rng.randrange(360),rng.randrange(390); ellipse(x,y,1,1,"#576779")
    for i in range(7):
        x=i*65-35;poly([(x,370),(x+22,225+i%2*43),(x+40,370)],"#13253a")
    poly([(0,450),(360,397),(360,640),(0,640)],"#111f30")
    for i in range(7):line([(180,420),(i*90-90,640)],"#24374a")
    # Portal opens independently of the character; sparks travel around its rim.
    rx=10+43*a["portal"]
    ellipse(255,307,rx+7,105,None,"#314d68",5)
    ellipse(255,307,rx,96,"#173b51",glow,3)
    for i in range(12):
        ang=i*math.tau/12+a["phase"]
        ellipse(255+(rx+9)*math.cos(ang),307+105*math.sin(ang),2,2,glow)
    x=108+40*a["x"]; y=459-5*abs(a["gait"])
    ellipse(x,y+8,34,8,"#0a111d")
    for sign in (-1,1):
        knee=(x+sign*12+12*a["gait"]*sign,y-28)
        line([(x+sign*9,y-57),knee,(x+sign*15+20*a["gait"]*sign,y)],"#111827",12)
    poly([(x-15,y-103),(x+15,y-103),(x+28,y-47),(x-27-5*a["gait"],y-47)],cloth)
    line([(x+12,y-94),(x+24+10*a["reach"],y-77-19*a["reach"]),
          (x+30+24*a["reach"],y-68-36*a["reach"])],cloth,11)
    ellipse(x+30+24*a["reach"],y-68-36*a["reach"],5,5,"#b5a698")
    ellipse(x,y-120,19,23,cloth)
    ellipse(x+7,y-120,12,15,"#172331")
    line([(x+9,y-121),(x+14,y-121)],glow,2)
    return im
