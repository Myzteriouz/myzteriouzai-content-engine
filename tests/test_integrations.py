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
        if stage=='metaphor':return {'metaphor':'ant colony','limitation':'not identical','visual_plan':['scene'],'mappings':['scout=search']}
        if stage=='script':
            e=copy.deepcopy(self.e);e['caption']+='\nSource: '+self.topic['url'];return e
        if stage=='voice':return {'beats':self.e['beats'],'voice_direction':self.e['voice_direction']}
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
