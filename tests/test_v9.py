import unittest
from pathlib import Path
from unittest.mock import patch
from v9.benchmark import manifest, preflight, score, validate_manifest, POLICY, WEIGHTS

class HybridBenchmark(unittest.TestCase):
    def test_preflight_memory(self):
        self.assertEqual(preflight("tooncomposer",14.56)["status"],"blocked_preflight")
        self.assertEqual(preflight("wan22",14.56)["status"],"blocked_preflight")
    def test_bf16(self):
        self.assertEqual(preflight("framepack",14.56)["status"],"blocked_preflight")
    def test_layered_art(self):
        self.assertEqual(preflight("rigby2d",14.56)["status"],"blocked_preflight")
        self.assertEqual(preflight("rigby2d",14.56,layered_art=True)["status"],"eligible_for_experiment")
    def test_keyframes(self):
        self.assertEqual(preflight("tooncrafter",14.56)["status"],"blocked_preflight")
        self.assertEqual(preflight("tooncrafter",14.56,two_keyframes=True)["status"],"eligible_for_experiment")
    def test_license(self):
        self.assertEqual(preflight("ml_motion_inbetweener",80)["status"],"blocked_preflight")
    @patch("v9.benchmark.verify_jobs")
    def test_manifest(self,verify):
        verify.return_value={"approved_packet_sha256":"a","job_sha256":"j","jobs":[{"beat":1,"image_sha256":"i","seed":3}]}
        with self.assertRaises(ValueError): manifest(Path("."),"wrong",1,"hybrid")
        m=manifest(Path("."),"a",1,"hybrid")
        validate_manifest(m)
        m["publish_allowed"]=True
        with self.assertRaises(ValueError): validate_manifest(m)
    def test_scoring(self):
        candidate={"status":"pending_external_review","blockers":[],"benchmark_sha256":"b","video_sha256":"v","route":"animatediff"}
        rev={**candidate,"reviewer":"external","evidence":"visual","ratings":{k:10 for k in WEIGHTS},"checks":{k:"pass" for k in ("identity","independent_subject_motion","no_artifacts","story_alignment","license_verified")}}
        result=score(candidate,rev)
        self.assertEqual(result["score"],100)
        self.assertFalse(result["publish_allowed"])
        self.assertFalse(result["production_ready"])
        rev["checks"]["identity"]="fail"
        self.assertEqual(score(candidate,rev)["status"],"rejected_visual_quality")
        rev["video_sha256"]="other"
        with self.assertRaises(ValueError): score(candidate,rev)
    def test_quantized_requires_verified_dual_device(self):
        self.assertEqual(preflight("ltx13b_nf4",14.56)["status"],"blocked_preflight")
        self.assertEqual(preflight("ltx13b_nf4",14.56,dual_gpu_verified=True)["status"],"eligible_for_experiment")
    def test_rmib_needs_3d_rig(self):
        self.assertEqual(preflight("rmib",14.56)["status"],"blocked_preflight")
    def test_invalid_vram(self):
        with self.assertRaises(ValueError): preflight("animatediff",float("nan"))

if __name__=="__main__": unittest.main()
