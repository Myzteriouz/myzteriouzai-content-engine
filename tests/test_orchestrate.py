import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from factory.orchestrate import check_voice_manifest,plan,storyboard,verify_storyboard,build
from factory.pipeline import digest
class TestOrchestrator(unittest.TestCase):
    def setUp(self):
        self.episode=json.loads(Path('factory/episode.json').read_text())
    def test_plan_blocks_publish(self):
        p=plan(self.episode);self.assertFalse(p['publish_allowed']);self.assertEqual(p['status'],'awaiting_gate1')
    def test_retention_required(self):
        e=copy.deepcopy(self.episode);e['retention']['cold_open_seconds']=0
        with self.assertRaises(ValueError):plan(e)
    def test_realism_required(self):
        e=copy.deepcopy(self.episode);e['voice_direction']['layer']='missing'
        with self.assertRaises(ValueError):plan(e)
    def test_voice_review_and_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            v=Path(d)/'voice';v.write_bytes(b'test')
            m={'plan_sha256':'id','voice_sha256':digest(v),'source':'offline_fallback','human_listening_review':'pass','reviewer':'human'}
            with self.assertRaises(ValueError):check_voice_manifest(m,v,'id')
            m['source']='directed_synthetic';m['human_listening_review']='unreviewed'
            with self.assertRaises(ValueError):check_voice_manifest(m,v,'id')
            m['human_listening_review']='pass';self.assertTrue(check_voice_manifest(m,v,'id'))
            with self.assertRaises(ValueError):check_voice_manifest(m,v,'different')
    def test_caption_requires_depth(self):
        e=copy.deepcopy(self.episode);e["caption"]="AI-generated visuals and narration."
        with self.assertRaises(AssertionError):plan(e)
    def test_storyboard_gate_and_tamper(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);plates=root/"plates.png";Image.new("RGB",(900,600),(110,130,140)).save(plates)
            gate1=plan(self.episode)["plan_sha256"];folder=root/"storyboard"
            with self.assertRaises(ValueError):storyboard(self.episode,plates,"bad",folder)
            s=storyboard(self.episode,plates,gate1,folder)
            self.assertEqual(s["instagram_caption"],self.episode["caption"])
            self.assertEqual({f["beat"] for f in s["frames"]},set(range(1,len(self.episode["beats"])+1)))
            self.assertFalse(s["publish_allowed"])
            self.assertFalse(list(folder.glob("*.mp4")))
            token=s["storyboard_sha256"]
            self.assertEqual(verify_storyboard(self.episode,plates,folder,token,gate1),token)
            with self.assertRaises(ValueError):verify_storyboard(self.episode,plates,folder,None,gate1)
            changed=copy.deepcopy(self.episode);changed["caption"]+=" More detail."
            with self.assertRaises(ValueError):verify_storyboard(changed,plates,folder,token,plan(changed)["plan_sha256"])
            with patch("factory.orchestrate.subprocess.run") as run:
                with self.assertRaises(ValueError):build(self.episode,plates,None,{},gate1,root/"out.mp4")
                run.assert_not_called()
            frame=folder/s["frames"][0]["image"];frame.write_bytes(b"tampered")
            with self.assertRaises(ValueError):verify_storyboard(self.episode,plates,folder,token,gate1)
if __name__=='__main__':unittest.main()
