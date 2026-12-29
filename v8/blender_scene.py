"""Native Blender CPU Cycles renderer for the original reusable portal scene."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from v8.scene import state, PALETTES
s=json.loads(Path(sys.argv[sys.argv.index("--")+1]).read_text())
out=Path(sys.argv[sys.argv.index("--")+2])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def mat(name,hexcol,emission=False):
    rgb=tuple(int(hexcol[i:i+2],16)/255 for i in (1,3,5))
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*rgb,1)
    if emission:p.inputs["Emission Color"].default_value=(*rgb,1);p.inputs["Emission Strength"].default_value=3
    return m
bg,glow,cloth=PALETTES[s["palette"]]; dark=mat("floor",bg); suit=mat("cloak",cloth); neon=mat("portal",glow,True)
def obj(kind,name,loc,scale,material):
    if kind=="sphere":bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=loc)
    else:bpy.ops.mesh.primitive_cube_add(size=2,location=loc)
    o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(material);return o
obj("cube","ground",(0,0,-.2),(7,7,.2),dark)
for i in range(7):obj("cube","monolith"+str(i),(-4+i*1.4,3,1.1),(0.22,.4,1.1+(i%2)*.8),suit)
bpy.ops.mesh.primitive_torus_add(major_segments=40,minor_segments=8,location=(1.6,0,1.55),rotation=(math.pi/2,0,0),major_radius=1,minor_radius=.065)
portal=bpy.context.object;portal.data.materials.append(neon)
body=obj("sphere","body",(0,0,1.02),(.28,.2,.49),suit)
head=obj("sphere","hood",(0,0,1.68),(.25,.24,.27),suit)
eye=obj("sphere","visor",(0,-.21,1.69),(.19,.05,.06),neon)
legs=[obj("cube",f"leg{i}",(0,0,.4),(.095,.1,.32),suit) for i in range(2)]
arms=[obj("sphere",f"arm{i}",(0,0,1.05),(.085,.09,.29),suit) for i in range(2)]
def point(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.camera_add(location=(0,-9,3.6));cam=bpy.context.object;point(cam,(0,0,1.35));cam.data.type="ORTHO";cam.data.ortho_scale=8.8;scene.camera=cam
for loc,power,color in [((-3,-4,5),650,(.45,.65,1)),((3,1,4),850,(.2,1,.86))]:
    bpy.ops.object.light_add(type="AREA",location=loc);l=bpy.context.object;l.data.energy=power;l.data.color=color;l.data.shape="DISK";l.data.size=4;point(l,(0,0,1))
scene.world=bpy.data.worlds.new("night");scene.world.use_nodes=True;scene.world.node_tree.nodes.get("Background").inputs["Color"].default_value=(.015,.035,.065,1);scene.world.node_tree.nodes.get("Background").inputs["Strength"].default_value=.3
scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=8;scene.cycles.use_denoising=False
scene.render.resolution_x=s["width"];scene.render.resolution_y=s["height"];scene.render.resolution_percentage=100
scene.render.fps=s["fps"];scene.render.image_settings.file_format="PNG";scene.render.threads_mode="FIXED";scene.render.threads=2
frames=math.ceil(s["duration"]*s["fps"])
for i in range(frames):
    a=state(i/max(1,frames-1));x=a["x"]-.7
    body.location.x=head.location.x=eye.location.x=x
    for j,l in enumerate(legs):
        sign=2*j-1;l.location.x=x+sign*.13;l.rotation_euler.x=sign*a["gait"]*.8
    for j,l in enumerate(arms):
        sign=2*j-1;l.location.x=x+sign*.32;l.rotation_euler.y=-sign*(.2+a["reach"]*(1.25 if j else .1))
    portal.scale=(a["portal"],1,1)
    scene.render.filepath=str(out/f"frame-{i:06}.png");bpy.ops.render.render(write_still=True)
