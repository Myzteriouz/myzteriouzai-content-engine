"""V8.2 review-only assembly: require exact clips and explicit external shot reviews.
Use only reviews obtained through existing user/creative approval gates.
This validates record structure and bytes, not reviewer identity/authentication.
"""
import argparse
import subprocess
import sys
from pathlib import Path
from .director import read, require
from .motion_gate import candidate_gate
from zero_cost.ltx_runner import verify_jobs

def preflight(direction, jobs, clips, reviews):
    results=[]
    for job in jobs["jobs"]:
        beat=job["beat"]; name=f"beat-{beat:02d}"
        review_path=reviews/(name+".visual-review.json")
        result=candidate_gate(direction,jobs,beat,clips/(name+".mp4"),
                              read(clips/(name+".json")),
                              read(review_path) if review_path.is_file() else None)
        require(result["status"]=="assembly_review_only",
                f"{name} blocked: {result['status']}; {result['blockers']}; {result['warnings']}")
        results.append(result)
    return results

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("direction","episode","jobs","clips","reviews","voice","plates","out"):
        p.add_argument("--"+name,required=True,type=Path)
    a=p.parse_args()
    jobs=verify_jobs(a.jobs.resolve().parent)
    preflight(read(a.direction),jobs,a.clips,a.reviews)
    # Delegate existing narration and renderer checks only after all V8.2 visual gates pass.
    cmd=[sys.executable,"-m","zero_cost.assemble"]
    for name in ("episode","jobs","clips","voice","plates","out"):
        cmd.extend(["--"+name,str(getattr(a,name).resolve())])
    subprocess.run(cmd,check=True)
if __name__=="__main__":main()
