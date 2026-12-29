"""Original observatory proof. Local CPU Cycles, no external assets or network."""
import bpy, math, random, sys
from pathlib import Path
import os
from mathutils import Vector
from math import sin, cos, pi
out=Path(sys.argv[sys.argv.index("--")+1]); W,H,FPS=map(int,sys.argv[sys.argv.index("--")+2:][:3])
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
rng=random.Random(26)
def mat(name,c,metal=0,rough=.6,em=0,noise=False):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    n=m.node_tree.nodes; p=n.get("Principled BSDF");p.inputs["Base Color"].default_value=(*c,1);p.inputs["Metallic"].default_value=metal;p.inputs["Roughness"].default_value=rough
    p.inputs["Emission Color"].default_value=(*c,1);p.inputs["Emission Strength"].default_value=em
    if noise:
        tex=n.new("ShaderNodeTexNoise");tex.inputs["Scale"].default_value=7;tex.inputs["Detail"].default_value=3
        ramp=n.new("ShaderNodeValToRGB");ramp.color_ramp.elements[0].position=.2;ramp.color_ramp.elements[0].color=(*(x*.38 for x in c),1);ramp.color_ramp.elements[1].position=.8;ramp.color_ramp.elements[1].color=(*(min(1,x*1.6) for x in c),1)
        m.node_tree.links.new(tex.outputs["Fac"],ramp.inputs[0]);m.node_tree.links.new(ramp.outputs[0],p.inputs["Base Color"])
        bump=n.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.36;bump.inputs["Distance"].default_value=.14;m.node_tree.links.new(tex.outputs["Fac"],bump.inputs["Height"]);m.node_tree.links.new(bump.outputs[0],p.inputs["Normal"])
    return m
stone=mat("Weathered basalt",(.043,.085,.093),.18,.8,noise=True)
slate=mat("Layered slate",(.095,.155,.15),.25,.7,noise=True)
brass=mat("Oxidised bronze",(.45,.22,.075),.68,.28,noise=True)
steel=mat("Ceramic dark alloy",(.075,.13,.15),.7,.29,noise=True)
gold=mat("Warm etched light",(.9,.35,.055),.25,.4,2.5)
cyan=mat("Mineral blue light",(.035,.7,.83),.2,.4,3)
white=mat("Pale core",(.55,.85,.81),.25,.4,4)
def finish(o,name,m,bevel=0,parent=None,smooth=False):
    o.name=name;o.data.materials.append(m)
    if parent:o.parent=parent
    if bevel:
        b=o.modifiers.new("Worn edges","BEVEL");b.width=bevel;b.segments=2
        n=o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
    return o
def cube(name,loc,scale,m,bevel=0,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=2,location=loc);o=bpy.context.object;o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,name,m,bevel,parent)
def cyl(name,loc,r,depth,m,verts=32,parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=loc)
    return finish(bpy.context.object,name,m,.025,parent)
def sphere(name,loc,r,m,parent=None,ico=False):
    if ico:bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r,location=loc)
    else:bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=r,location=loc)
    return finish(bpy.context.object,name,m,parent=parent,smooth=not ico)
def torus(name,loc,major,minor,m,parent=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=8,location=loc,rotation=rot,major_radius=major,minor_radius=minor)
    return finish(bpy.context.object,name,m,parent=parent,smooth=True)
def empty(name,loc=(0,0,0),parent=None):
    o=bpy.data.objects.new(name,None);sc.collection.objects.link(o);o.location=loc
    if parent:o.parent=parent
    return o
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat("-Z","Y").to_euler()
def area(name,loc,power,col,size,target):
    d=bpy.data.lights.new(name,"AREA");d.energy=power;d.color=col;d.shape="DISK";d.size=size
    o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;aim(o,target);return o
def point(name,loc,power,col):
    d=bpy.data.lights.new(name,"POINT");d.energy=power;d.color=col;d.shadow_soft_size=.5
    o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;return o
# Architectural scale and parallax. Original geometry, no reference character.
cube("Foundation",(0,2,-.23),(10,13,.22),stone,.06)
for x in range(-3,4):
    for y in range(-4,9):
        cube("Tiled stone",(x*1.47,y*1.47,-.035),(.71,.71,.075),slate if (x+y)%4==0 else stone,.035)
for side in (-1,1):
    for k in range(5):
        x=side*(3.7+.12*(k%2));y=-2+k*3.2
        cube("Column base",(x,y,.16),(.64,.64,.16),brass,.06)
        cube("Column shaft",(x,y,2.8),(.44,.44,2.65),stone,.10)
        for z in (.42,1.02,4.5,5.25):
            cube("Column band",(x,y,z),(.5,.5,.065),brass,.025)
        cube("Column capital",(x,y,5.52),(.68,.68,.23),slate,.05)
        for s in (-1,1):
            cube("Fine vertical inlay",(x+s*.35,y-.45,2.8),(.026,.025,1.9),brass,.01)
    cube("Side wall",(side*5.2,5,2.6),(.3,9,3),stone,.08)
# Vast aperture at end of corridor.
for k in range(5):
    a=(k-2)*1.1
    cube("Distant wall rib",(a,9.7,3.0),(.35,.45,3),stone,.05)
for z,r in [(0.055,1.95),(.075,1.66),(.095,1.40)]:
    torus("Engraved dais",(0,2,z),r,.018,brass)
cyl("Raised central dais",(0,2,.13),1.28,.26,stone,64)
for i in range(36):
    a=i*2*pi/36;x,y=1.83*cos(a),2+1.83*sin(a)
    o=cube("Radial inlay",(x,y,.07),(.10,.018,.012),gold if i%6==0 else brass,.003);o.rotation_euler.z=a
# Monument: rotating gimbal, segmented bronze halo, luminous crystal.
pivot=empty("Observatory mechanism",(0,2,2.2))
torus("Outer gyroscope",(0,0,0),1.65,.07,brass,pivot,(pi/2,0,0))
torus("Fine halo",(0,0,0),1.52,.018,gold,pivot,(pi/2,0,0))
ring2=empty("Secondary gimbal",parent=pivot)
torus("Inner gyroscope",(0,0,0),1.12,.05,steel,ring2,(pi/2,0,0))
for i in range(24):
    a=i*2*pi/24
    o=cube("Halo tooth",(1.65*cos(a),0,1.65*sin(a)),(.13,.12,.044),brass,.025,pivot);o.rotation_euler.y=-a
crystal=sphere("Signal mineral",(0,0,0),.52,cyan,pivot,ico=True);crystal.scale=(.8,.8,1.58)
torus("Equatorial sensor",(0,0,0),.65,.028,white,pivot)
# Animated mechanical probe: central body plus two hinged sensor arms.
probe=empty("Independent probe")
core=sphere("Probe hull",(0,0,0),.40,steel,probe,ico=True)
core.scale=(1,.78,.72)
sphere("Probe lens",(0,-.30,0),.20,white,probe)
torus("Lens mount",(0,-.32,0),.24,.045,brass,probe,(pi/2,0,0))
for i in range(8):
    a=i*pi/4
    o=cube("Probe armor tile",(.34*cos(a),0,.26*sin(a)),(.09,.17,.07),brass,.018,probe);o.rotation_euler.y=-a
arms=[]
for sign in (-1,1):
    joint=empty("Sensor joint",(sign*.34,0,.02),probe)
    cube("Sensor strut",(sign*.23,0,0),(.26,.06,.07),steel,.04,joint)
    sphere("Hinge",(0,0,0),.10,brass,joint)
    cube("Sensor fin",(sign*.43,0,.01),(.13,.16,.035),brass,.025,joint)
    sphere("Sensor glow",(sign*.51,-.03,0),.055,cyan,joint)
    arms.append((sign,joint))
# Dust motes remain subtle; split geometry for real motion and depth.
dust=[]
for i in range(58):
    x,y,z=rng.uniform(-3.4,3.4),rng.uniform(-3,8),rng.uniform(.3,5)
    o=sphere("Dust mote",(x,y,z),rng.uniform(.008,.024),gold if i%4==0 else slate,ico=True)
    dust.append((o,x,y,z,rng.random()*pi*2))
key=area("Cool window",(-4,-1,6.5),1250,(.35,.69,1),5,(0,2,1.3))
rim=area("Amber shaft",(3,4,5.8),1700,(1,.45,.13),3,(0,2,1.5))
fill=area("Front softbox",(0,-5,3),350,(.65,.75,1),4,(0,2,1.5))
pulse=point("Crystal illumination",(0,2,2.2),90,(.13,.72,1))
pLight=point("Probe lens scatter",(0,0,0),18,(.2,.75,1))
sc.world=bpy.data.worlds.new("Deep atmosphere");sc.world.use_nodes=True
sc.world.node_tree.nodes["Background"].inputs[0].default_value=(.018,.032,.043,1);sc.world.node_tree.nodes["Background"].inputs[1].default_value=.22
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam
cam.data.lens=32;cam.data.clip_end=100
sc.render.engine=os.environ.get("V82_ENGINE","CYCLES");sc.cycles.device="CPU";sc.cycles.samples=int(os.environ.get("V82_SAMPLES","8"));sc.cycles.use_denoising=False
sc.eevee.taa_render_samples=12
sc.render.threads_mode="FIXED";sc.render.threads=int(os.environ.get("V82_THREADS","2"));sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.resolution_percentage=100
sc.render.fps=FPS;sc.render.image_settings.file_format="PNG";sc.render.image_settings.color_mode="RGB"
sc.view_settings.view_transform="AgX"
# Restrained practical bloom via compositor.
sc.use_nodes=True;nodes=sc.node_tree.nodes;links=sc.node_tree.links;nodes.clear()
r=nodes.new("CompositorNodeRLayers");g=nodes.new("CompositorNodeGlare");g.glare_type="FOG_GLOW";g.quality="MEDIUM";g.threshold=1.25
c=nodes.new("CompositorNodeComposite");links.new(r.outputs["Image"],g.inputs["Image"]);links.new(g.outputs["Image"],c.inputs["Image"])
for i in range(int(os.environ.get("V82_START_FRAME","0")),int(os.environ.get("V82_MAX_FRAMES",10*FPS))):
    t=i/FPS
    # Camera cuts at 4 and 7; advance the probe independent of viewpoint.
    u=min(t/4,1); probe.location=(-.55+.55*u,-2.0+2.45*u,1.05+.12*sin(t*2))
    probe.rotation_euler=(.05*sin(t*2),.19*sin(t*1.7),-.14*sin(t*1.8))
    for s,j in arms:j.rotation_euler.y=s*(.3+.65*(.5+.5*sin(t*2.1)))
    pivot.rotation_euler.z=.13*t;ring2.rotation_euler=(.45*sin(t*.8),.32*t,.18*t)
    crystal.rotation_euler.z=t*.6;crystal.scale=(.8+.04*sin(t*3),.8+.04*sin(t*3),1.58)
    pulse.data.energy=65+100*(.5+.5*sin(t*1.9));pLight.location=probe.location+Vector((0,-.4,0))
    for o,x,y,z,phase in dust:o.location=(x+.09*sin(t*.7+phase),y+.14*t,z+.08*sin(t+phase))
    if t<4:
        cam.location=(.4-.75*u,-7.0+1.6*u,2.2-.2*u);cam.data.lens=32;aim(cam,(0,1.4,2.05))
    elif t<7:
        v=(t-4)/3;cam.location=(1.6-.75*v,-1.9+.10*v,1.25+.2*v);cam.data.lens=48;aim(cam,(0,.58,1.18))
    else:
        v=(t-7)/3;probe.location=(.65+.25*v,1.0+.25*v,1.05-.2*v)
        cam.location=(2.65-1.2*v,-5.5-1.0*v,2.85+.8*v);cam.data.lens=34;aim(cam,(0,2,2))
        pulse.data.energy=180+130*v
    sc.render.filepath=str(out/f"frame-{i:05d}.png");bpy.ops.render.render(write_still=True)
