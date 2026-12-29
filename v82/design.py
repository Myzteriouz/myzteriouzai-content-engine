"""New-story direction proposals, never an amendment to a previously approved plan."""
import argparse, json, math
from pathlib import Path
from .director import POLICY, canonical, require

PALETTES={
 "mystery":{"shadow":"#101A2B","mid":"#343D65","surface":"#A9A4AD","accent":"#D9A455","effect":"#E9CF99"},
 "industrial":{"shadow":"#14252A","mid":"#31454A","surface":"#B6B0A1","accent":"#B67543","effect":"#49B9C3"},
 "wonder":{"shadow":"#152B39","mid":"#365B75","surface":"#C6DBD1","accent":"#D1A061","effect":"#8DD4D5"},
 "melancholy":{"shadow":"#222335","mid":"#474958","surface":"#AFB1B6","accent":"#AE795D","effect":"#E2CCB8"}
}
# Emotion determines optical grammar. Each scene still needs original assets and acting.
GRAMMAR={
 "anticipation": (85,"intimate close","slow motivated creep","low-key side light","restrained distant glint","cut"),
 "curiosity": (50,"medium","small tracking move","soft edge light","subtle environment response","cut"),
 "scale": (24,"wide","measured dolly retreat","strong separation of foreground and background","deep atmospheric layers","cut"),
 "tension": (40,"medium close","stable frame with movement led by subject","directional contrast","one interaction-driven accent","cut"),
 "revelation": (35,"reveal wide","motivated rise or retreat","reserved warm accent brightens","single reveal-driven visual event","cut"),
 "reflection": (70,"intimate or still","hold after subject settles","soft fading rim","minimal motion after performance","dissolve")
}
def propose(template):
    """Template contains theme, a timeline, user-authored emotions and subject actions."""
    theme=template.get("theme");require(theme in PALETTES,"unknown theme")
    shots=template.get("shots",[]);require(isinstance(shots,list) and 1<=len(shots)<=30,"expected 1–30 shots")
    cast=template.get("cast",[]);ids=[c.get("id") for c in cast]
    require(len(ids)==len(set(ids)) and all(isinstance(x,str) and x for x in ids),"duplicate or invalid cast")
    require(all(c.get("identity_anchor") for c in cast),"every cast needs an identity anchor")
    cursor=0.0;rows=[]
    for i,s in enumerate(shots,1):
        emotion=s.get("emotion");require(emotion in GRAMMAR,"unknown emotion")
        seconds=s.get("seconds");require(isinstance(seconds,(int,float)) and math.isfinite(seconds) and .5<=seconds<=15,"invalid shot duration")
        require(all(isinstance(s.get(k),str) and s[k].strip() for k in ("subject","action","start_pose","end_pose","purpose")),"shot needs concrete acting and purpose")
        require(s["start_pose"]!=s["end_pose"],"camera-only animation not allowed")
        route=s.get("route","blender");require(route in {"blender","artist_animation","authorized_video_provider"},"unsupported route")
        cast_ids=s.get("cast_ids",[]);require(all(x in ids for x in cast_ids),"unregistered identity")
        lens,framing,camera,light,vfx,transition=GRAMMAR[emotion]
        if s.get("ink_accent"):
            require(emotion in {"revelation","tension"} and bool(s.get("ink_reason")),"ink effect needs a specific dramatic purpose")
            transition="2d_ink_accent";vfx="brief original brush event with direction motivated by action"
        end=cursor+seconds
        rows.append(dict(beat=i,start=cursor,end=end,emotion=emotion,lens_mm=lens,framing=framing,
            camera_move=camera,light_design=light,vfx=vfx,transition=transition,
            cast_ids=cast_ids,identity_anchors=[c["identity_anchor"] for c in cast if c["id"] in cast_ids],
            subject=s["subject"],action=s["action"],start_pose=s["start_pose"],end_pose=s["end_pose"],
            purpose=s["purpose"],route=route,ink_reason=s.get("ink_reason"),human_review="pending"))
        cursor=end
    result=dict(schema="v8.2.proposal.1",status="requires_new_creative_approval",theme=theme,
      palette=PALETTES[theme],duration=cursor,cast=cast,shots=rows,**POLICY)
    result["proposal_sha256"]=canonical(result)
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--template",required=True);p.add_argument("--out",required=True)
    a=p.parse_args();result=propose(json.loads(Path(a.template).read_text(encoding="utf-8")))
    with Path(a.out).open("x",encoding="utf-8") as f:json.dump(result,f,indent=2);f.write("\n")
    print(result["proposal_sha256"])
if __name__=="__main__":main()
