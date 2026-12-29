import copy,json,tempfile,unittest
from pathlib import Path
from factory.pipeline import validate,metrics,approved,digest
import hashlib
class TestFactory(unittest.TestCase):
    def setUp(self):self.e=json.loads(Path('factory/episode.json').read_text())
    def test_episode(self): self.assertTrue(validate(self.e))
    def test_wrong_account(self):
        e=copy.deepcopy(self.e);e['account']='wrong'
        with self.assertRaises(AssertionError):validate(e)
    def test_missing_disclosure(self):
        e=copy.deepcopy(self.e);e['caption']='hello'
        with self.assertRaises(AssertionError):validate(e)
    def test_gap(self):
        e=copy.deepcopy(self.e);e['beats'][1]['start']+=.1
        with self.assertRaises(AssertionError):validate(e)
    def test_metrics_zero(self):self.assertIsNone(metrics(0,0,0,10,28)['shares_per_reach'])
    def test_metrics_ratio(self):self.assertAlmostEqual(metrics(100,5,4,14,28)['shares_per_reach'],.05)
    def test_approval_exact(self):
        with tempfile.TemporaryDirectory() as temp:
            f=Path(temp)/'v';f.write_bytes(b'video');cap=self.e['caption']
            pack={'video_sha256':digest(f),'caption_sha256':hashlib.sha256(cap.encode()).hexdigest(),'destination':'@myzteriouzai','status':'awaiting_human_approval'}
            token=pack['video_sha256']+':'+pack['caption_sha256']
            self.assertFalse(approved(pack,f,cap,token))
            pack['voice_review']={'human_listening_review':'pass'};pack['plan_sha256']='reviewed-plan'
            self.assertFalse(approved(pack,f,cap,'yes'))
            self.assertFalse(approved(pack,f,cap+'edited',token))
            self.assertFalse(approved(pack,f,cap,token))
            pack['storyboard_sha256']='reviewed-storyboard'
            self.assertFalse(approved(pack,f,cap,token))
            pack['motion_manifest_sha256']='reviewed-motion';pack['motion_review']='pass'
            self.assertTrue(approved(pack,f,cap,token))
            f.write_bytes(b'changed');self.assertFalse(approved(pack,f,cap,token))
if __name__=='__main__':unittest.main()
