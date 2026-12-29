"""Daily draft queue CLI. No uploads, scheduling side effects, or auto-approval."""
import argparse,json,datetime as dt,os,tempfile,shutil
from pathlib import Path
from factory.intelligence import fetch_feeds,parse_feed,rank,Feedback
from factory.agents import creative_pipeline,configured_gateway
from factory.providers import generation_requests
from factory.genres import idea_topics,GENRES
from factory.production import MODES

def write_new(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    # Exclusive create avoids overwriting a prior day's results or approval.
    with path.open("x",encoding="utf-8") as f:json.dump(obj,f,indent=2,ensure_ascii=False);f.write("\n")
def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest="action",required=True)
    a=s.add_parser("trends");a.add_argument("--config",required=True);a.add_argument("--fixture");a.add_argument("--history");a.add_argument("--out",required=True)
    a=s.add_parser("mysteries");a.add_argument("--history");a.add_argument("--genre",choices=GENRES);a.add_argument("--limit",type=int,default=5);a.add_argument("--out",required=True)
    a=s.add_parser("draft");a.add_argument("--trends",required=True);a.add_argument("--out-dir",required=True);a.add_argument("--limit",type=int,default=1);a.add_argument("--production-mode",choices=MODES)
    a=s.add_parser("metrics");a.add_argument("--db",required=True);a.add_argument("--input");a.add_argument("--out",required=True)
    args=p.parse_args()
    if args.action=="trends":
        cfg=json.loads(Path(args.config).read_text())
        if args.fixture:items=parse_feed(Path(args.fixture).read_bytes(),"local_fixture");errors=[]
        else:items,errors=fetch_feeds(cfg["feeds"],set(cfg["allowed_hosts"]))
        seen={p.parent.name for p in Path(args.history).rglob("plan.json")} if args.history else set()
        result={"generated_at":dt.datetime.now(dt.timezone.utc).isoformat(),"source_errors":errors,"trends":rank(items,seen=seen)}
        write_new(args.out,result)
    elif args.action=="mysteries":
        if not 1<=args.limit<=5:raise ValueError("limit must be 1–5")
        seen={p.parent.name for p in Path(args.history).rglob("plan.json")} if args.history else set()
        write_new(args.out,{"trends":idea_topics(seen,args.genre,args.limit),"fiction":True})
    elif args.action=="draft":
        if not 1<=args.limit<=5:raise ValueError("limit must be 1–5")
        data=json.loads(Path(args.trends).read_text());provider=configured_gateway()
        for topic in data["trends"][:args.limit]:
            folder=Path(args.out_dir)/topic["id"];target=folder/"plan.json"
            files=("plan.json","episode.json","generation_requests.json")
            mode=args.production_mode or ("hybrid_anime" if topic.get("mode")=="fiction" else "cinematic_realism")
            if folder.exists():
                if all((folder/name).is_file() for name in files):
                    existing=json.loads((folder/"episode.json").read_text())
                    if existing.get("production",{}).get("mode")!=mode:
                        raise ValueError(f"existing queue uses another production mode; use a new queue: {folder}")
                    continue
                raise ValueError(f"incomplete existing queue: {folder}")
            result=creative_pipeline(topic,provider,mode)
            folder.parent.mkdir(parents=True,exist_ok=True)
            temp=Path(tempfile.mkdtemp(prefix=".draft-",dir=folder.parent))
            try:
                write_new(temp/files[0],result["plan"])
                write_new(temp/files[1],result["episode"])
                write_new(temp/files[2],generation_requests(result["plan"]))
                temp.rename(folder)
            finally:
                if temp.exists():shutil.rmtree(temp)
    else:
        db=Feedback(args.db)
        try:
            if args.input:
                for row in json.loads(Path(args.input).read_text()):db.record(row)
            write_new(args.out,db.recommendations())
        finally:db.close()
if __name__=="__main__":main()
