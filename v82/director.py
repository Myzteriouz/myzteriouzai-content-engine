"""Read-only V8.2 direction overlay. It cannot change a storyboard, route, or approval."""
import argparse, hashlib, json, math, pathlib, re, shutil
from pathlib import Path
POLICY = dict(budget_inr=0, allow_paid_services=False, allow_credit_purchases=False,
              publish_allowed=False)
def require(ok, message):
    if not ok: raise ValueError(message)
def canonical(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),
                                   ensure_ascii=True,allow_nan=False).encode()).hexdigest()
def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()
def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))
def within(root,name):
    p=(root/name).resolve()
    require(p.is_relative_to(root) and p.is_file(),f"missing or outside packet: {name}")
    return p
def checked_packet(root,jobs_root):
    root=Path(root).resolve();jobs_root=Path(jobs_root).resolve()
    m=read(root/"review_manifest.json"); j=read(jobs_root/"jobs.json")
    require(m["review_sha256"]==canonical({k:v for k,v in m.items() if k!="review_sha256"}),"review hash changed")
    require(j["job_sha256"]==canonical({k:v for k,v in j.items() if k!="job_sha256"}),"job hash changed")
    require(j.get("approved_packet_sha256")==m["review_sha256"],"jobs not bound to reviewed packet")
    require(j.get("plan_sha256")==m["plan_sha256"],"jobs plan mismatch")
    require(all(j.get(k)==v for k,v in POLICY.items()),"unsafe job policy")
    require(m.get("publish_allowed") is False,"packet must be review-only")
    for path,digest in m["files"].items():
        require(sha(within(root,path))==digest,f"reviewed bytes changed: {path}")
    e=read(root/"episode.json");p=read(root/"plan.json")
    require(p["episode"]==e and p["plan_sha256"]==m["plan_sha256"],"plan episode mismatch")
    require(j["episode_sha256"]==m["files"]["episode.json"],"episode hash changed")
    require(j["production_mode"]==e["production"]["mode"],"production mode changed")
    shots=e["production"]["shots"];motion=e["motion"]["shots"];beats=e["beats"];jobs=j["jobs"]
    require(len(shots)==len(motion)==len(jobs)==len(beats)>0,"one distinct job per beat required")
    require([s["beat"] for s in shots]==[s["beat"] for s in jobs]==[s["beat"] for s in motion]==list(range(1,len(shots)+1)),"beat order changed")
    require(len({s["image_sha256"] for s in jobs})==len(jobs),"duplicate references")
    end=0
    for n,(s,mo,b,job) in enumerate(zip(shots,motion,beats,jobs),1):
        require(math.isfinite(b["start"]) and math.isfinite(b["end"]) and abs(b["start"]-end)<.001 and b["end"]>b["start"],"invalid timeline")
        end=b["end"];seconds=b["end"]-b["start"]
        require(abs(job["seconds"]-seconds)<.001,"duration changed")
        require(mo["script"]==b["caption"],"script changed")
        require(s["route"]==job["source_route"],"route change requires new approval")
        name=f"stills/beat-{n:02d}.png"
        require(job["image"]==name and m["files"].get(name)==job["image_sha256"],"reference changed")
        require(sha(within(jobs_root,name))==job["image_sha256"],"job reference bytes changed")
        require(all(s.get(k) for k in ("acting","framing","camera_move","light_design","vfx","continuity_anchor","transition_execution")),"incomplete direction")
        require(18<=s["lens_mm"]<=135,"unsupported lens")
    require(abs(end-e["duration"])<.001,"episode length changed")
    require((root/"caption.txt").read_text(encoding="utf-8").strip()==e["caption"].strip(),"caption changed")
    return m,j,e
def direction(root,jobs_root,original_episode=None):
    m,j,e=checked_packet(root,jobs_root)
    if original_episode is not None:
        original=read(original_episode)
        keys=("title","caption","beats","duration")
        require(all(original[k]==e[k] for k in keys),"previously approved narrative changed")
    rows=[]
    for b,s,job,mo in zip(e["beats"],e["production"]["shots"],j["jobs"],e["motion"]["shots"]):
        # Direction already approved/reviewed is carried literally, not rewritten.
        rows.append(dict(beat=s["beat"],start=b["start"],end=b["end"],script=b["caption"],
            reference=job["image"],reference_sha256=job["image_sha256"],route=s["route"],
            motion_prompt=job["prompt"],acting=s["acting"],expression=s.get("expression"),
            environment_motion=s.get("environment_motion"),framing=s["framing"],lens_mm=s["lens_mm"],
            blocking=s.get("blocking"),camera_move=s["camera_move"],lighting=s["light_design"],
            vfx=s["vfx"],transition=s["transition_execution"],continuity=s["continuity_anchor"],
            start_pose=mo["start_pose"],end_pose=mo["end_pose"],quality_review="pending",
            requirements=["subject motion independent of camera","identity and material continuity",
            "intentional contrast and readable silhouette","motivated lens and spatial axis",
            "effects react to story, not repeated overlays","no cut or prompt changes without review"]))
    result=dict(schema="v8.2.direction.1",episode_id=e["id"],episode_sha256=j["episode_sha256"],
        plan_sha256=m["plan_sha256"],review_sha256=m["review_sha256"],job_sha256=j["job_sha256"],
        duration=e["duration"],palette=e["art_direction"]["palette"],production_mode=j["production_mode"],
        voice_direction=e.get("voice_direction"),cast=e["production"]["cast"],
        caption=e["caption"],shots=rows,previous_narrative_verified=original_episode is not None,
        render_status="not_rendered",creative_approval_status="external_user_approval_required",
        human_review="pending",**POLICY)
    result["direction_sha256"]=canonical(result)
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--packet",required=True);p.add_argument("--jobs",required=True)
    p.add_argument("--original-episode");p.add_argument("--out",required=True)
    a=p.parse_args();out=Path(a.out)
    result=direction(a.packet,a.jobs,a.original_episode)
    with out.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2,ensure_ascii=False);f.write("\n")
    print(json.dumps({k:result[k] for k in ("direction_sha256","duration","render_status","publish_allowed")}))
if __name__=="__main__":main()
