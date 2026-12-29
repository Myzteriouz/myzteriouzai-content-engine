import copy,datetime as dt,json,tempfile,unittest
from pathlib import Path
from factory.intelligence import parse_feed,rank,Feedback,fetch_feeds
from factory.agents import creative_pipeline,Gateway
from factory.providers import generation_requests,receipt
from factory.daily import write_new
RSS=b'''<rss><channel><item><title>AI agents and testing</title><link>https://example.org/agents</link><pubDate>Tue, 29 Dec 2026 00:00:00 GMT</pubDate><description>Testing models using evidence</description></item></channel></rss>'''
class TestIntegrations(unittest.TestCase):
    def setUp(self):
        self.e=json.loads(Path('factory/episode.json').read_text());self.topic=rank(parse_feed(RSS,'fixture'),now=dt.datetime(2026,12,29,tzinfo=dt.timezone.utc))[0]
    def test_ranking_dedup_and_seen(self):
        t=parse_feed(RSS,'fixture');now=dt.datetime(2026,12,29,tzinfo=dt.timezone.utc)
        self.assertEqual(len(rank(t+t,now=now)),1)
        self.assertEqual(rank(t,now=now,seen=[self.topic['id']]),[])
        self.assertEqual(rank(t,now=now+dt.timedelta(days=45)),[])
    def test_reject_entity(self):
        with self.assertRaises(ValueError):parse_feed(b'<!DOCTYPE rss [<!ENTITY bad "x">]><rss/>','fixture')
    def test_allowlist(self):
        with self.assertRaises(ValueError):fetch_feeds(['http://example.org/feed'],{'example.org'})
    def test_gateway(self):
        with self.assertRaises(ValueError):Gateway('http://example.org/v1','model')
        self.assertEqual(Gateway('http://localhost:11434/v1','local').url,'http://localhost:11434/v1/chat/completions')
    def fake(self,stage,system,data):
        if stage=='research':return {'claims':['Evidence from fixture'], 'source_ids':[self.topic['id']],'risk_notes':[]}
        if stage=='world':return {'kind':'nature','setting':'forest','technical_mechanism':'coordination','continuity':'same ants','fiction_label':'ILLUSTRATIVE VISUALIZATION'}
        if stage=='style':return {'presets':['dreamy_anime'],'reason':'clear movement','palette':'warm gold and blue','continuity':'consistent ants','contrast_reason':''}
        if stage=='motion':return {'shots':[{'beat':i,'script':b['caption'],'subject':'ant','action':'walk across trail','technical_link':'routing','start_pose':'left','end_pose':'right','camera':'macro follow','lighting':'dawn','continuity':'same ants','still_prompt':'ant at left','motion_prompt':'ant walks right','motion_type':'translation','style_id':'dreamy_anime','transition':'cut','transition_reason':''} for i,b in enumerate(self.e['beats'],1) if b['plate']!=3]}
        if stage=='alignment':return {'decision':'pass','beats':[{'beat':i,'decision':'pass','reason':'shows routing'} for i,b in enumerate(self.e['beats'],1) if b['plate']!=3]}
        if stage=='metaphor':return {'metaphor':'ant colony','limitation':'not identical','visual_plan':['scene'],'mappings':['scout=search']}
        if stage=='script':
            e=copy.deepcopy(self.e);e['caption']+='\nSource: '+self.topic['url'];return e
        if stage=='voice':return {'beats':self.e['beats'],'voice_direction':{**self.e['voice_direction'],'voice_profile':{'gender':'male','register':'medium_low','tone':'warm_soothing','pace_multiplier':1.12}}}
        return {'plates_prompt':'Three nature scenes','shot_list':['macro'],'diagram':{'nodes':[{'id':'a','label':'INPUT','slot':0},{'id':'b','label':'RESULT','slot':5}],'edges':[['a','b']]},'overlays':[]}
    def test_pipeline_and_requests(self):
        out=creative_pipeline(self.topic,self.fake)
        self.assertFalse(out['publish_allowed']);self.assertEqual(out['status'],'awaiting_gate1')
        self.assertEqual(generation_requests(out['plan'])['voice']['seconds'],28)
        with tempfile.TemporaryDirectory() as d:
            v=Path(d)/'v';a=Path(d)/'a';v.write_bytes(b'visual');a.write_bytes(b'audio')
            self.assertEqual(receipt(out['plan'],v,a,'mock','directed_synthetic')['human_listening_review'],'pending')
            with self.assertRaises(ValueError):receipt(out['plan'],v,a,'mock','robotic')
    def test_generic_render(self):
        from renderer.cinematic_reel import render_frame, W, H
        from PIL import Image
        e=creative_pipeline(self.topic,self.fake)["episode"]
        plates=[Image.new("RGB",(180,320),(190,130,90))]*3
        for t in (0,1.9,4,25):
            self.assertEqual(render_frame(plates,e["beats"],t,e["scene"]).size,(W,H))
    def test_dark_hook_gate(self):
        from factory.orchestrate import plan
        e=copy.deepcopy(self.e);e["beats"][0]["end"]=1.5;e["beats"][1]["start"]=1.5
        with self.assertRaises(ValueError):plan(e)
    def test_reject_invented_source(self):
        def bad(stage,system,data):
            if stage=='research':return {'claims':['unverified'],'source_ids':['wrong']}
            return self.fake(stage,system,data)
        with self.assertRaises(ValueError):creative_pipeline(self.topic,bad)
    def test_motion_rejects_camera_only_and_false_future(self):
        from factory.motion import validate_motion
        e=creative_pipeline(self.topic,self.fake)["episode"]
        bad=copy.deepcopy(e);bad["motion"]["shots"][0]["motion_type"]="camera_pan"
        with self.assertRaises(ValueError):validate_motion(bad)
        bad=copy.deepcopy(e);bad["alignment"]["beats"][0]["decision"]="reject"
        with self.assertRaises(ValueError):validate_motion(bad)
        bad=copy.deepcopy(e);bad["world"]["kind"]="future_2090"
        with self.assertRaises(ValueError):validate_motion(bad)
    def test_v5_individual_storyboard_and_voice_profile(self):
        from factory.orchestrate import plan,storyboard,verify_storyboard,check_voice_manifest
        from factory.motion import narrative_indices,requests,verify_clips
        from PIL import Image
        e=creative_pipeline(self.topic,self.fake)["episode"];h=plan(e)["plan_sha256"]
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);src=root/"stills";src.mkdir()
            for i in narrative_indices(e):Image.new("RGB",(180,320),(100+i,50,120)).save(src/f"beat-{i:02d}.png")
            packet=storyboard(e,src,h,root/"story");token=packet["storyboard_sha256"]
            self.assertEqual(verify_storyboard(e,src,root/"story",token,h),token)
            self.assertEqual(len(requests(e,h,token)["clips"]),len(narrative_indices(e)))
            with self.assertRaises(ValueError):verify_clips(e,{},h,token)
            voice=root/"voice";voice.write_bytes(b"fixture")
            from factory.pipeline import digest
            m={"plan_sha256":h,"voice_sha256":digest(voice),"source":"directed_synthetic","human_listening_review":"pass","reviewer":"fixture"}
            with self.assertRaises(ValueError):check_voice_manifest(m,voice,h,e["voice_direction"]["voice_profile"])
            m.update(voice_profile=e["voice_direction"]["voice_profile"],casting_listening_review="pass")
            self.assertTrue(check_voice_manifest(m,voice,h,e["voice_direction"]["voice_profile"]))
    def test_blender_keyframes_contract(self):
        from factory.animate import validate_spec
        x={"duration":2,"tracks":[{"object":"wheel","keys":[{"time":0,"rotation_euler":[0,0,0]},{"time":2,"rotation_euler":[0,6.28,0]}]}]}
        validate_spec(x,2)
        x["tracks"][0]["keys"][1]["rotation_euler"]=[0,0,0]
        with self.assertRaises(ValueError):validate_spec(x,2)
    def test_animation_art_director(self):
        from factory.styles import validate_style,validate_shot_styles,PRESETS
        e=creative_pipeline(self.topic,self.fake)["episode"]
        self.assertGreaterEqual(len(PRESETS),9)
        self.assertTrue(validate_shot_styles(e))
        self.assertIn("Original art direction",generation_requests(plan=e and creative_pipeline(self.topic,self.fake)["plan"])["image"]["shots"][0]["prompt"])
        bad=copy.deepcopy(e);bad["art_direction"]["presets"]=["dreamy_anime","retro_noir"]
        with self.assertRaises(ValueError):validate_shot_styles(bad)
        bad["art_direction"]["contrast_reason"]="comparison of states"
        bad["motion"]["shots"][-1]["style_id"]="retro_noir"
        with self.assertRaises(ValueError):validate_shot_styles(bad)
        bad["motion"]["shots"][-1]["transition_reason"]="show verified result"
        self.assertTrue(validate_shot_styles(bad))
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'plan.json';write_new(p,{'a':1})
            with self.assertRaises(FileExistsError):write_new(p,{'a':2})
    def test_metrics_use_latest(self):
        with tempfile.TemporaryDirectory() as d:
            db=Feedback(Path(d)/'test.sqlite')
            r={'post_id':'1','observed_at':'2026-12-28T00:00:00Z','format':'nature','reach':100,'shares':1,'saves':4,'avg_watch':10,'duration':20}
            db.record(r);db.record({**r,'observed_at':'2026-12-29T00:00:00Z','shares':5});db.record({**r,'post_id':'2','reach':0})
            result=db.recommendations();db.close()
            self.assertEqual(result[0]['posts'],1);self.assertAlmostEqual(result[0]['median_share_rate'],.05);self.assertEqual(result[0]['decision'],'experiment')
if __name__=='__main__':unittest.main()
