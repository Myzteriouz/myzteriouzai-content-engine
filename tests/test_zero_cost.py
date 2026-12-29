import json, pathlib, tempfile, unittest
from zero_cost.prepare import canonical, manifest_hash
from zero_cost.ltx_runner import verify_jobs

class ZeroCostTests(unittest.TestCase):
    def test_policy_and_image_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp)
            image=root/'ref.png';image.write_bytes(b'fixture')
            import hashlib
            p={'budget_inr':0,'allow_paid_services':False,'allow_credit_purchases':False,
               'model':'ltxv-2b-0.9.6-distilled','publish_allowed':False,
               'jobs':[{'image':'ref.png','image_sha256':hashlib.sha256(b'fixture').hexdigest(),
               'width':384,'height':704,'num_frames':49}]}
            def save(body):
                (root/'jobs.json').write_text(json.dumps({**body,'job_sha256':canonical(body)}))
            save(p);self.assertEqual(verify_jobs(root)['budget_inr'],0)
            for key,value in [('budget_inr',1),('allow_paid_services',True),('allow_credit_purchases',True),('publish_allowed',True)]:
                save({**p,key:value})
                with self.assertRaises(ValueError):verify_jobs(root)
            save(p);image.write_bytes(b'changed')
            with self.assertRaises(ValueError):verify_jobs(root)
    def test_exact_manifest(self):
        m={'files':{'x':'abc'},'publish_allowed':False}
        h=canonical(m);self.assertEqual(manifest_hash({**m,'review_sha256':h}),h)
        self.assertNotEqual(manifest_hash({**m,'publish_allowed':True,'review_sha256':h}),h)
