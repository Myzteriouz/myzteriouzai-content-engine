"""Blender background worker: animate named objects in an original prepared .blend.
Internal worker only; production must use factory.orchestrate after Gate 2.
Supports independent translation/rotation of limbs, wheels, vehicles, planets, etc.
"""
import bpy,sys,json,math
from pathlib import Path
args=sys.argv[sys.argv.index("--")+1:]
spec=json.loads(Path(args[0]).read_text())
out=Path(args[1]).resolve()
scene=bpy.context.scene
scene.render.resolution_x=720;scene.render.resolution_y=1280
scene.render.resolution_percentage=100;scene.render.fps=30
scene.frame_start=1;scene.frame_end=max(1,math.ceil(float(spec["duration"])*30))
for track in spec["tracks"]:
    obj=bpy.data.objects.get(track["object"])
    if obj is None:raise ValueError("missing scene object "+track["object"])
    obj.rotation_mode="XYZ"
    for key in track["keys"]:
        frame=1+round(float(key["time"])*30)
        if frame>scene.frame_end+1:raise ValueError("keyframe out of duration")
        for field in ("location","rotation_euler","scale"):
            if field in key:
                setattr(obj,field,key[field])
                obj.keyframe_insert(data_path=field,frame=frame)
if scene.camera is None:raise ValueError("approved scene needs a camera")
scene.render.image_settings.file_format="FFMPEG"
scene.render.ffmpeg.format="MPEG4";scene.render.ffmpeg.codec="H264"
scene.render.ffmpeg.audio_codec="NONE"
scene.render.filepath=str(out)
bpy.ops.render.render(animation=True)
