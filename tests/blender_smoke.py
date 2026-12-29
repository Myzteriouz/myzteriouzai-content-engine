"""Standalone Blender integration smoke: configure and evaluate original test rig.
No episode, approvals, provider calls or animation clip produced.
Run: blender -b -t 2 --python-exit-code 1 --python tests/blender_smoke.py
"""
import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from renderer.blender_keyframes import configure
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add()
rig=bpy.context.object;rig.name="Rig";bone=rig.pose.bones[0].name
bpy.ops.mesh.primitive_uv_sphere_add()
face=bpy.context.object;face.name="Face"
face.shape_key_add(name="Basis");face.shape_key_add(name="Blink")
face.data.shape_keys.key_blocks["Blink"].data[0].co.z-=.1
mat=bpy.data.materials.new("Coat");face.data.materials.append(mat)
bpy.ops.object.camera_add(location=(0,-5,2));cam=bpy.context.object
scene=bpy.context.scene;scene.camera=cam
bpy.ops.object.light_add(type="AREA");light=bpy.context.object
spec={"duration":2,"tracks":[
 {"kind":"bone","object":rig.name,"target":bone,"keys":[{"time":0,"rotation_euler":[0,0,0]},{"time":1.9,"rotation_euler":[.6,0,0]}]},
 {"kind":"shape_key","object":face.name,"target":"Blink","keys":[{"time":0,"value":0},{"time":1.9,"value":1}]},
 {"kind":"camera","object":cam.name,"keys":[{"time":0,"lens":35},{"time":1.9,"lens":50}]},
 {"kind":"light","object":light.name,"keys":[{"time":0,"energy":50},{"time":1.9,"energy":100}]}],
 "toon_materials":[{"name":"Coat","colors":[[.1,.2,.3],[.5,.6,.7],[.8,.9,1]]}]}
configure(spec,scene)
scene.frame_set(1);assert abs(rig.pose.bones[bone].rotation_euler.x)<.01
scene.frame_set(58)
assert abs(rig.pose.bones[bone].rotation_euler.x-.6)<.01
assert abs(face.data.shape_keys.key_blocks["Blink"].value-1)<.01
assert abs(cam.data.lens-50)<.01
assert abs(light.data.energy-100)<.01
assert any(n.bl_idname=="ShaderNodeShaderToRGB" for n in mat.node_tree.nodes)
print("V7 BLENDER SMOKE PASS: pose, face, optics, light, toon nodes")
