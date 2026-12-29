"""Draft-only CLI: validate episodes, make hash-bound review packs, record metrics.
No posting credentials, clients, network calls or automatic publication.
"""
import argparse, hashlib, json, re, subprocess
from pathlib import Path

def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def validate(e):
    assert e['account']=='@myzteriouzai', 'wrong destination'
    assert 22<=e['duration']<=35, 'duration'
    assert e['beats'][0]['start']==0 and e['beats'][-1]['end']==e['duration']
    for i,b in enumerate(e['beats']):
        assert b['start']<b['end'] and 0<=b['plate']<=3
        assert 0<len(b['caption'].split())<=18
        if i: assert abs(e['beats'][i-1]['end']-b['start'])<1e-6,'gap or overlap'
    assert 'AI-generated' in e['caption'],'disclosure'
    assert len(re.findall(r'#[A-Za-z0-9_]+',e['caption']))<=5,'too many hashtags'
    assert e['claims'],'fact check required'
    return True
def review(e,video):
    validate(e)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
    v=next(s for s in probe['streams'] if s['codec_type']=='video')
    assert (v['width'],v['height'])==(1080,1920)
    assert abs(float(probe['format']['duration'])-e['duration'])<.2
    assert any(s['codec_type']=='audio' for s in probe['streams'])
    return {'episode':e['id'],'destination':e['account'],'video_sha256':digest(video),'caption':e['caption'],'caption_sha256':hashlib.sha256(e['caption'].encode()).hexdigest(),'duration':e['duration'],'status':'awaiting_human_approval','publish_allowed':False}
def approved(pack, video, caption, human_confirmation):
    # A caller must supply the exact explicit user-approved fingerprint.
    # This returns eligibility for a manual handoff only, never posts.
    fingerprint=pack['video_sha256']+':'+pack['caption_sha256']
    return (human_confirmation==fingerprint and pack['status']=='awaiting_human_approval'
            and pack['destination']=='@myzteriouzai' and digest(video)==pack['video_sha256']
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
