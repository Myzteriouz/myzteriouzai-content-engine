"""Private, hash-bound V7.1 handoff. No paid endpoints or model inference."""
import argparse, hashlib, json, math, pathlib, shutil
ROOT=pathlib.Path(__file__).resolve().parent
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def canonical(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest()
def manifest_hash(m):return canonical({k:v for k,v in m.items() if k!="review_sha256"})
def prepare(root, approval, out):
    root=pathlib.Path(root).resolve();out=pathlib.Path(out).resolve()
    m=json.loads((root/"review_manifest.json").read_text())
    if approval!=m["review_sha256"] or approval!=manifest_hash(m):raise ValueError("exact approved packet hash required")
    for rel,sha in m["files"].items():
        p=(root/rel).resolve()
        if not p.is_relative_to(root) or digest(p)!=sha:raise ValueError("changed approved asset: "+rel)
    e=json.loads((root/"episode.json").read_text())
    p=json.loads((root/"plan.json").read_text())
    if p["episode"]!=e or p["plan_sha256"]!=m["plan_sha256"]:raise ValueError("plan mismatch")
    # Request metadata comes from the verified, approved original packet, not arbitrary provider URLs.
    if out.exists():raise FileExistsError(out)
    out.mkdir(parents=True)
    (out/"stills").mkdir()
    jobs=[]
    prod={s["beat"]:s for s in e["production"]["shots"]}
    for s in e["motion"]["shots"]:
        i=s["beat"];beat=e["beats"][i-1];d=beat["end"]-beat["start"]
        rel=f"stills/beat-{i:02d}.png";src=root/rel
        if rel not in m["files"]:raise ValueError("unapproved reference")
        shutil.copyfile(src,out/rel)
        shot=prod[i]
        # Chronological, literal video prompt. No provider prompt enhancement or remote API.
        prompt=" ".join([s["motion_prompt"],shot["framing"],shot["continuity_anchor"],
            "Original cinematic painted hybrid anime; preserve the exact reference character identity, costume and composition. No extra characters or text. Subject movement, not a still-image zoom."])
        jobs.append(dict(beat=i,seconds=d,image=rel,image_sha256=m["files"][rel],
          frame_rate=24,num_frames=1+8*math.ceil(d*24/8),width=384,height=704,seed=17001+i,
          prompt=prompt,source_route=shot["route"]))
    packet={"schema":1,"budget_inr":0,"allow_paid_services":False,"allow_credit_purchases":False,
       "model":"ltxv-2b-0.9.6-distilled","approved_packet_sha256":approval,"plan_sha256":m["plan_sha256"],
       "episode_sha256":m["files"]["episode.json"],"production_mode":e["production"]["mode"],"publish_allowed":False,"jobs":jobs}
    packet["job_sha256"]=canonical(packet)
    (out/"jobs.json").write_text(json.dumps(packet,indent=2)+"\n")
    shutil.copyfile(ROOT/"ltx_runner.py",out/"ltx_runner.py")
    shutil.copyfile(ROOT/"kaggle_free_gpu.ipynb",out/"kaggle_free_gpu.ipynb")
    # Never include user voice reference in a GPU dataset.
    return packet
def main():
    a=argparse.ArgumentParser();a.add_argument("--approved-dir",required=True);a.add_argument("--approval",required=True);a.add_argument("--out",required=True)
    args=a.parse_args();p=prepare(args.approved_dir,args.approval,args.out)
    print(json.dumps({"jobs":len(p["jobs"]),"job_sha256":p["job_sha256"],"budget_inr":0,"state":"ready_for_free_gpu"},indent=2))
if __name__=="__main__":main()
