import os
import json
import tempfile
import unittest
import subprocess
from pathlib import Path
from unittest.mock import patch
import numpy as np
from v82.director import canonical,sha,POLICY
from v82.motion_gate import frame_metrics,candidate_gate,REVIEW_KEYS,inspect_media
from v82.assemble import preflight
from zero_cost.ltx_runner import PIN

class MotionGateTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        self.clip=self.root/"beat-01.mp4";self.clip.write_bytes(b"synthetic candidate")
        self.jobs={"job_sha256":"j","episode_sha256":"e","plan_sha256":"p",
            "approved_packet_sha256":"r","model":"ltxv-2b-0.9.6-distilled",
            "jobs":[{"beat":1,"seconds":2,"image_sha256":"s","source_route":"authorized_video_provider"}]}
        self.direction={"schema":"v8.2.direction.1","job_sha256":"j","episode_sha256":"e",
            "plan_sha256":"p","review_sha256":"r","shots":[{"beat":1,"start":0,"end":2,
            "reference_sha256":"s","route":"authorized_video_provider"}],**POLICY}
        self.direction["direction_sha256"]=canonical(self.direction)
        self.receipt={"beat":1,"sha256":sha(self.clip),"job_sha256":"j",
            "plan_sha256":"p","approved_packet_sha256":"r","model":self.jobs["model"],
            "revision":PIN,"budget_inr":0,"publish_allowed":False}
        self.media={"duration":2,"width":540,"height":960,"fps":30,"full_decode":"pass",
                    "motion":{"suspicious_color_drift":False,"static_warning":False}}
        self.review={"beat":1,"video_sha256":sha(self.clip),"direction_sha256":self.direction["direction_sha256"],
            "job_sha256":"j","decision":"accept_for_review_only","reviewer":"synthetic test fixture",
            "checks":{k:"pass" for k in REVIEW_KEYS},"warnings_acknowledged":[],
            "evidence":"Synthetic test fixture; no real approval."}
    def tearDown(self): self.temp.cleanup()
    def evaluate(self,receipt=None,review=None,media=None):
        return candidate_gate(self.direction,self.jobs,1,self.clip,
            self.receipt if receipt is None else receipt,review,
            media=self.media if media is None else media)
    def test_pending_is_not_assembly(self):
        self.assertEqual(self.evaluate()["status"],"requires_visual_review")
    def test_bound_external_review_not_publish(self):
        r=self.evaluate(review=self.review)
        self.assertEqual(r["status"],"assembly_review_only")
        self.assertIs(r["publish_allowed"],False)
    def test_explicit_rejection_overrides_review(self):
        r=self.evaluate({**self.receipt,"visual_review":"REJECTED"},self.review)
        self.assertEqual(r["status"],"blocked")
    def test_short_clip_blocks(self):
        r=self.evaluate(review=self.review,media={**self.media,"duration":1.375})
        self.assertIn("duration differs from reviewed beat",r["blockers"])
        self.assertEqual(r["status"],"blocked")
    def test_unverified_location_provenance_blocks(self):
        r=self.evaluate({**self.receipt,"revision":"wrong"},self.review)
        self.assertEqual(r["status"],"blocked")
    def test_changed_clip_blocks(self):
        self.clip.write_bytes(b"tamper")
        self.assertEqual(self.evaluate(review=self.review)["status"],"blocked")
    def test_changed_direction_blocks(self):
        self.direction["shots"][0]["start"]=.5
        with self.assertRaisesRegex(ValueError,"direction hash mismatch"):self.evaluate()
    def test_review_hash_must_match(self):
        self.assertEqual(self.evaluate(review={**self.review,"direction_sha256":"other"})["status"],"blocked")
    def test_missing_identity_review_blocks(self):
        self.review["checks"].pop("identity")
        self.assertEqual(self.evaluate(review=self.review)["status"],"blocked")
    def test_warn_acknowledgement_requires_exact_record(self):
        media={**self.media,"motion":{"suspicious_color_drift":True}}
        r=self.evaluate(review=self.review,media=media)
        self.assertEqual(r["status"],"blocked")
        self.review["warnings_acknowledged"]=r["warnings"]
        self.assertEqual(self.evaluate(review=self.review,media=media)["status"],"assembly_review_only")
    def test_pixel_motion_does_not_pass_review(self):
        a=np.zeros((12,64,64,3),np.uint8)
        a[:,:,:,:]=25
        for t in range(12):a[t,20:40,t:t+15]=[150,120,90]
        m=frame_metrics(a)
        self.assertFalse(m["suspicious_color_drift"]);self.assertFalse(m["static_warning"])
        self.assertEqual(self.evaluate(media={**self.media,"motion":m})["status"],"requires_visual_review")
    def test_color_corruption_flags(self):
        a=np.full((12,64,64,3),24,np.uint8);a[0,20:40,20:40]=[150,120,90]
        a[1:]=np.random.default_rng(19).integers(0,256,(11,64,64,3),dtype=np.uint8)
        m=frame_metrics(a)
        self.assertTrue(m["suspicious_color_drift"])
        self.assertGreater(m["sustained_color_drift_fraction"],.5)
    def test_static_warning(self):
        self.assertTrue(frame_metrics(np.zeros((8,16,16,3),np.uint8))["static_warning"])
    def test_gate_requires_every_beat(self):
        (self.root/"beat-01.json").write_text(json.dumps(self.receipt))
        with patch("v82.motion_gate.inspect_media",return_value=self.media):
            with self.assertRaisesRegex(ValueError,"requires_visual_review"):
                preflight(self.direction,self.jobs,self.root,self.root)
            (self.root/"beat-01.visual-review.json").write_text(json.dumps(self.review))
            self.assertEqual(preflight(self.direction,self.jobs,self.root,self.root)[0]["status"],"assembly_review_only")
    def test_missing_frame_despite_matching_duration(self):
        media = dict(self.media, decoded_frames=59, unique_frames=59)
        self.assertEqual(self.evaluate(review=self.review, media=media)["status"], "blocked")

    def test_repeated_frame_requires_explicit_review(self):
        media = dict(self.media, decoded_frames=60, unique_frames=59)
        result = self.evaluate(media=media)
        self.assertTrue(result["warnings"])
        self.assertNotEqual(self.evaluate(review=self.review, media=media)["status"], "assembly_review_only")
        reviewed = dict(self.review, warnings_acknowledged=result["warnings"])
        self.assertEqual(self.evaluate(review=reviewed, media=media)["status"], "assembly_review_only")

    def test_real_encoded_synthetic_media_decode(self):
        f=self.root/"generated.mp4"
        subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=size=540x960:rate=30:duration=2",
          "-c:v","libx264","-threads","2","-pix_fmt","yuv420p",str(f)],check=True,timeout=45)
        self.receipt["sha256"]=sha(f)
        self.clip=f
        result=candidate_gate(self.direction,self.jobs,1,self.clip,self.receipt)
        self.assertEqual(result["media"]["full_decode"],"pass")
        self.assertEqual(result["status"],"requires_visual_review")
        self.assertFalse(result["publish_allowed"])
if __name__=="__main__":unittest.main()
