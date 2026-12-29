"""Draft-only CLI: validate episodes, make hash-bound review packs, record metrics.
No posting credentials, clients, network calls or automatic publication.
"""
import argparse, hashlib, json, re, subprocess
from pathlib import Path

def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ensure(condition,message="validation failed"):
    if not condition:raise AssertionError(message)
def validate(e):
    ensure(e['account']=='@myzteriouzai','wrong destination')
    ensure(22<=e['duration']<=35,'duration')
    ensure(e['beats'][0]['start']==0 and e['beats'][-1]['end']==e['duration'],'timeline bounds')
    for i,b in enumerate(e['beats']):
        ensure(b['start']<b['end'] and 0<=b['plate']<=3,'beat bounds')
        ensure(0<len(b['caption'].split())<=18,'caption length')
        if i: ensure(abs(e['beats'][i-1]['end']-b['start'])<1e-6,'gap or overlap')
    ensure('AI-generated' in e['caption'],'disclosure')
    ensure(len(re.findall(r'#[A-Za-z0-9_]+',e['caption']))<=5,'too many hashtags')
    ensure(e['claims'],'fact check required')
    return True
def validate_mystery_caption(caption):
    ensure(isinstance(caption,str) and len(caption.split())>=100 and len(caption)<=2200,"mystery caption must contain 100+ words and <=2200 characters")
    sections=("The premise:","What it explores:","Keep in mind:","Question:")
    offsets=[caption.find(x) for x in sections]
    ensure(offsets[0]>0 and all(a<b for a,b in zip(offsets,offsets[1:])),"mystery caption missing reflective sections")
    return True
def validate_educational_caption(caption):
    """Check structure, not truth; human technical review is still required."""
    ensure(isinstance(caption,str) and 100<=len(caption.split()),"caption needs additional technical detail")
    ensure(len(caption)<=2200,"caption exceeds 2200 characters")
    sections=("How it works:","Example:","Keep in mind:","Takeaway:")
    offsets=[caption.find(label) for label in sections]
    ensure(offsets[0]>0 and all(a<b for a,b in zip(offsets,offsets[1:])),"caption missing educational sections")
    for i,label in enumerate(sections):
        end=offsets[i+1] if i+1<len(offsets) else len(caption)
        ensure(len(caption[offsets[i]+len(label):end].split())>=8,"caption section lacks detail")
    return True
def review(e,video):
    validate(e)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
    v=next(s for s in probe['streams'] if s['codec_type']=='video')
    ensure((v['width'],v['height'])==(1080,1920),'resolution')
    ensure(abs(float(probe['format']['duration'])-e['duration'])<.2,'duration mismatch')
    ensure(any(s['codec_type']=='audio' for s in probe['streams']),'audio missing')
    return {'episode':e['id'],'destination':e['account'],'video_sha256':digest(video),'caption':e['caption'],'caption_sha256':hashlib.sha256(e['caption'].encode()).hexdigest(),'duration':e['duration'],'status':'awaiting_human_approval','voice_review':{'human_listening_review':'pending'},'publish_allowed':False}
def approved(pack, video, caption, human_confirmation):
    # A caller must supply the exact explicit user-approved fingerprint.
    # This returns eligibility for a manual handoff only, never posts.
    fingerprint=pack['video_sha256']+':'+pack['caption_sha256']
    return (human_confirmation==fingerprint and pack['status']=='awaiting_human_approval'
            and pack.get('voice_review',{}).get('human_listening_review')=='pass'
            and (not pack.get('production_mode') or (pack.get('production_quality_review')=='pass' and bool(pack.get('audio_diagnostics'))))
            and bool(pack.get('plan_sha256')) and bool(pack.get('storyboard_sha256')) and bool(pack.get('motion_manifest_sha256')) and pack.get('motion_review')=='pass' and pack['destination']=='@myzteriouzai' and digest(video)==pack['video_sha256']
            and hashlib.sha256(caption.encode()).hexdigest()==pack['caption_sha256'])
def metrics(reach,shares,saves,avg_watch,duration):
    if min(reach,shares,saves,avg_watch)<0 or duration<=0: raise ValueError('invalid metrics')
    return {'shares_per_reach':shares/reach if reach else None,'saves_per_reach':saves/reach if reach else None,'average_watch_ratio':avg_watch/duration}
def main():
    p=argparse.ArgumentParser();p.add_argument('episode');p.add_argument('--video');p.add_argument('--out');a=p.parse_args()
    e=json.loads(Path(a.episode).read_text());validate(e)
    result=review(e,a.video) if a.video else {'valid':True,'draft_only':True}
    if a.out:Path(a.out).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
