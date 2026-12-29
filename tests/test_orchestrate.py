import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from factory.orchestrate import check_voice_manifest,plan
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
if __name__=='__main__':unittest.main()
