"""Artifact handoff contracts for image, audio, and optional cinematic video generation.

Connectors are operated by the approved host (ChatGPT Sound/ImageGen or a
user-configured local tool); the repo never invents credentials or claims a render.
"""
from pathlib import Path
from factory.pipeline import digest
from factory.styles import styled_prompt
from factory.production import production_prompt,direction

def generation_requests(plan):
    e=plan["episode"];d=e.get("scene",{})
    if not d.get("plates_prompt"):raise ValueError("scene prompt missing")
    result={
      "plan_sha256":plan["plan_sha256"],
      "image":{"requires":"gate1_plan_approval","kind":"image_triptych","prompt":d["plates_prompt"],"layout":"3 equal vertical plates in a 3:2 contact sheet"},
      "voice":{"requires":"gate2_script_images_and_caption_approval","kind":"directed_speech","direction":e["voice_direction"],"seconds":e["duration"],"transcript":[{"start":b["start"],"end":b["end"],"text":b["caption"]} for b in e["beats"]]},
      "publish_allowed":False
    }
    if e.get("motion"):
        result["image"]={"requires":"gate1_plan_approval","kind":"individual_storyboard_stills","shots":[{"beat":s["beat"],"prompt":styled_prompt(s,"still_prompt")+(production_prompt(e,s["beat"]) if e.get("production") else ""),"style_id":s["style_id"],"filename":f"beat-{s['beat']:02d}.png","aspect_ratio":"9:16"} for s in e["motion"]["shots"]]}
        result["motion"]={"requires":"gate2_explicit_approval","request_command":"python -m factory.orchestrate motion-requests","no_still_pan_fallback":True}
    if e.get("production"):
        result["production_mode"]=e["production"]["mode"]
        result["motion"]["routes"]=[direction(e,s["beat"]) for s in e["motion"]["shots"]]
    return result
def receipt(plan,plates,voice,provider,source,reviewer=None):
    if source not in {"own_recording","directed_synthetic"}:raise ValueError("robotic fallback rejected")
    for path in (plates,voice):
        if not Path(path).is_file() or not Path(path).stat().st_size:raise ValueError("missing generated asset")
    return {"plan_sha256":plan["plan_sha256"],"visual_sha256":digest(plates),"voice_sha256":digest(voice),"provider":provider,"source":source,"human_listening_review":"pending","reviewer":reviewer,"publish_allowed":False}
