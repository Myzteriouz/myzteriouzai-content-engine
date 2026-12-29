"""Draft assembly from actual review-pending LTX clips and conditioned narration.
No final approval is fabricated. Existing cinematic compositor still does captions and transitions.
"""
import argparse,json,pathlib,subprocess,sys
from factory.motion import check_clip
from factory.pipeline import digest,review
from factory.quality import audio_diagnostics
from zero_cost.ltx_runner import verify_jobs, PIN
def main():
    p=argparse.ArgumentParser();p.add_argument("--episode",type=pathlib.Path,required=True);p.add_argument("--jobs",type=pathlib.Path,required=True);p.add_argument("--clips",type=pathlib.Path,required=True);p.add_argument("--voice",type=pathlib.Path,required=True);p.add_argument("--plates",type=pathlib.Path,required=True);p.add_argument("--out",type=pathlib.Path,required=True)
    a=p.parse_args();e=json.loads(a.episode.read_text());job=verify_jobs(a.jobs.parent)
    if digest(a.episode)!=job["episode_sha256"]:raise ValueError("episode changed")
    if a.out.exists():raise FileExistsError(a.out)
    clips={}
    for j in job["jobs"]:
        i=j["beat"];f=a.clips/f"beat-{i:02d}.mp4";r=json.loads((a.clips/f"beat-{i:02d}.json").read_text())
        if r["beat"]!=i or r["revision"]!=PIN or r["job_sha256"]!=job["job_sha256"] or r["sha256"]!=digest(f) or r["budget_inr"]!=0 or r["publish_allowed"] is not False:raise ValueError("unbound clip")
        check_clip(f,j["seconds"]);clips[str(i)]=str(f.resolve())
    voice=json.loads(a.voice.with_suffix(".review.json").read_text())
    if voice["sha256"]!=digest(a.voice) or voice["episode_sha256"]!=job["episode_sha256"] or voice["publish_allowed"] is not False:raise ValueError("voice changed")
    audio_diagnostics(a.voice,e["duration"])
    a.out.parent.mkdir(parents=True,exist_ok=True);m=a.out.with_suffix(".motion-clips.json");m.write_text(json.dumps(clips))
    root=pathlib.Path(__file__).resolve().parents[1]
    subprocess.run([sys.executable,str(root/"renderer/cinematic_reel.py"),"--motion-clips",str(m.resolve()),"--plates",str(a.plates.resolve()),"--voice",str(a.voice.resolve()),"--episode",str(a.episode.resolve()),"--output",str(a.out.resolve())],check=True)
    r=review(e,a.out);r.update({"audio_diagnostics":audio_diagnostics(a.out,e["duration"]),"status":"draft_requires_actual_human_motion_and_voice_review","publish_allowed":False})
    a.out.with_suffix(".review.json").write_text(json.dumps(r,indent=2)+"\n")
if __name__=="__main__":main()
