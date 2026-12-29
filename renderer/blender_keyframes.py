"""Internal Blender 4.x worker: original prepared scene, explicit animated channels."""
import bpy, sys, json, math
from pathlib import Path

def toon_material(name, colors):
    """Opt-in flat light bands in Eevee, without modifying geometry."""
    mat=bpy.data.materials.get(name)
    if mat is None:raise ValueError("missing toon material "+name)
    mat.use_nodes=True; nodes=mat.node_tree.nodes; nodes.clear();links=mat.node_tree.links
    diffuse=nodes.new("ShaderNodeBsdfDiffuse");diffuse.inputs["Color"].default_value=(1,1,1,1)
    rgb=nodes.new("ShaderNodeShaderToRGB");links.new(diffuse.outputs[0],rgb.inputs[0])
    ramp=nodes.new("ShaderNodeValToRGB");ramp.color_ramp.interpolation="CONSTANT"
    elements=ramp.color_ramp.elements
    for el in list(elements)[2:]:elements.remove(el)
    elements[0].position=0;elements[0].color=(*colors[0],1)
    elements[1].position=(len(colors)-1)/len(colors);elements[1].color=(*colors[-1],1)
    for i,c in enumerate(colors[1:-1],1):elements.new(i/len(colors)).color=(*c,1)
    links.new(rgb.outputs[0],ramp.inputs[0])
    emission=nodes.new("ShaderNodeEmission");links.new(ramp.outputs[0],emission.inputs["Color"])
    output=nodes.new("ShaderNodeOutputMaterial");links.new(emission.outputs[0],output.inputs["Surface"])

def apply_track(track,scene):
    kind=track.get("kind","object");obj=bpy.data.objects.get(track["object"])
    if obj is None:raise ValueError("missing scene object "+track["object"])
    if kind=="object" and obj.type in {"CAMERA","LIGHT"}:
        raise ValueError("camera or light cannot masquerade as subject")
    target=obj
    if kind=="bone":
        if obj.type!="ARMATURE":raise ValueError("bone track requires armature")
        target=obj.pose.bones.get(track["target"])
        if target is None:raise ValueError("missing pose bone "+track["target"])
    elif kind=="shape_key":
        shape_keys=getattr(obj.data,"shape_keys",None)
        target=shape_keys.key_blocks.get(track["target"]) if shape_keys else None
        if target is None or target==shape_keys.reference_key:raise ValueError("missing facial shape key")
    elif kind in {"camera","light"} and obj.type!=kind.upper():
        raise ValueError("wrong object type for optical track")
    if hasattr(target,"rotation_mode"):target.rotation_mode="XYZ"
    keyed={}
    for key in track["keys"]:
        frame=min(scene.frame_end,1+round(key["time"]*30))
        for field,value in key.items():
            if field=="time":continue
            owner=obj.data if field in {"lens","energy"} else target
            setattr(owner,field,value);owner.keyframe_insert(data_path=field,frame=frame)
            ident=owner.id_data
            keyed.setdefault(ident,set()).add(owner.path_from_id(field))
    # Apply interpolation only to the channels authored by this track.
    for ident,paths in keyed.items():
        anim=ident.animation_data
        action=anim.action
        for fc in action.fcurves:
            if fc.data_path in paths:
                for point in fc.keyframe_points:point.interpolation=track.get("interpolation","BEZIER")

def configure(spec,scene):
    scene.render.resolution_x=720;scene.render.resolution_y=1280
    scene.render.resolution_percentage=100;scene.render.fps=30;scene.render.fps_base=1
    scene.frame_start=1;scene.frame_end=max(1,math.ceil(float(spec["duration"])*30))
    if spec.get("toon_materials"):
        scene.render.engine="BLENDER_EEVEE_NEXT"
        for mat in spec["toon_materials"]:toon_material(mat["name"],mat["colors"])
    for tr in spec["tracks"]:apply_track(tr,scene)
    if scene.camera is None:raise ValueError("approved scene needs a camera")

def main():
    args=sys.argv[sys.argv.index("--")+1:];spec=json.loads(Path(args[0]).read_text())
    out=Path(args[1]).resolve();scene=bpy.context.scene
    configure(spec,scene)
    scene.render.image_settings.file_format="FFMPEG"
    scene.render.ffmpeg.format="MPEG4";scene.render.ffmpeg.codec="H264"
    scene.render.ffmpeg.audio_codec="NONE";scene.render.filepath=str(out)
    bpy.ops.render.render(animation=True)
if __name__=="__main__":main()
