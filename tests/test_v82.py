import copy,json,tempfile,unittest,wave
from pathlib import Path
from PIL import Image
from v82.director import canonical, sha, direction, POLICY
from v82.proof import ink_accent,make_sfx,compose

class V82DirectionTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.packet=self.root/"packet";self.jobs=self.root/"jobs"
        for d in (self.packet,self.jobs):(d/"stills").mkdir(parents=True)
        ref="stills/beat-01.png"
        Image.new("RGB",(180,320),(25,44,60)).save(self.packet/ref)
        (self.jobs/ref).write_bytes((self.packet/ref).read_bytes())
        shot=dict(beat=1,route="authorized_video_provider",acting="steps toward light",expression="curious",
            framing="wide",camera_move="dolly",light_design="gold rim",vfx="refraction",
            continuity_anchor="same scarf",transition_execution="cut",lens_mm=35)
        self.e=dict(id="synthetic",title="Question",duration=2,caption="fictional story",
          beats=[dict(start=0,end=2,caption="Where?")],production=dict(mode="hybrid_anime",shots=[shot],cast=[]),
          motion=dict(shots=[dict(beat=1,script="Where?",start_pose="near",end_pose="far")]),
          art_direction=dict(palette="gold and indigo"))
        self.write(self.packet/"episode.json",self.e);self.write(self.packet/"plan.json",dict(episode=self.e,plan_sha256="plan"))
        (self.packet/"caption.txt").write_text(self.e["caption"])
        self.m=dict(plan_sha256="plan",publish_allowed=False,files={x:sha(self.packet/x) for x in
             ["episode.json","plan.json","caption.txt",ref]})
        self.m["review_sha256"]=canonical(self.m);self.write(self.packet/"review_manifest.json",self.m)
        self.j=dict(**POLICY,approved_packet_sha256=self.m["review_sha256"],plan_sha256="plan",
          episode_sha256=self.m["files"]["episode.json"],production_mode="hybrid_anime",
          jobs=[dict(beat=1,image=ref,image_sha256=sha(self.jobs/ref),seconds=2,
              source_route="authorized_video_provider",prompt="original animation")])
        self.reseal()
    def write(self,p,x):p.write_text(json.dumps(x))
    def reseal(self):
        self.j.pop("job_sha256",None);self.j["job_sha256"]=canonical(self.j);self.write(self.jobs/"jobs.json",self.j)
    def test_exact_readonly_overlay(self):
        result=direction(self.packet,self.jobs,self.packet/"episode.json")
        self.assertTrue(result["previous_narrative_verified"])
        self.assertEqual(result["shots"][0]["route"],"authorized_video_provider")
        self.assertEqual(result["shots"][0]["quality_review"],"pending")
        self.assertEqual(result["render_status"],"not_rendered")
        self.assertFalse(result["publish_allowed"])
        self.assertEqual(result["direction_sha256"],canonical({k:v for k,v in result.items() if k!="direction_sha256"}))
    def test_reference_tamper(self):
        (self.jobs/"stills/beat-01.png").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError,"reference bytes changed"):direction(self.packet,self.jobs)
    def test_route_change_even_resealed(self):
        self.j["jobs"][0]["source_route"]="blender";self.reseal()
        with self.assertRaisesRegex(ValueError,"route change"):direction(self.packet,self.jobs)
    def test_budget_not_negotiable(self):
        self.j["budget_inr"]=1;self.reseal()
        with self.assertRaisesRegex(ValueError,"unsafe job policy"):direction(self.packet,self.jobs)
    def test_script_and_caption_preserved(self):
        modified=copy.deepcopy(self.e);modified["caption"]="different";p=self.root/"original.json";self.write(p,modified)
        with self.assertRaisesRegex(ValueError,"narrative changed"):direction(self.packet,self.jobs,p)
    def test_duration_rejected(self):
        self.j["jobs"][0]["seconds"]=1;self.reseal()
        with self.assertRaisesRegex(ValueError,"duration changed"):direction(self.packet,self.jobs)
    def test_tampered_manifest(self):
        self.m["publish_allowed"]=True;self.write(self.packet/"review_manifest.json",self.m)
        with self.assertRaisesRegex(ValueError,"review hash changed"):direction(self.packet,self.jobs)
    def test_asset_change(self):
        (self.packet/"caption.txt").write_text("changed")
        with self.assertRaisesRegex(ValueError,"reviewed bytes changed"):direction(self.packet,self.jobs)

class V82ProofTests(unittest.TestCase):
    def test_ink_is_motivated_and_animated(self):
        im=Image.new("RGB",(180,320),(20,60,80))
        self.assertEqual(ink_accent(im,1).tobytes(),im.tobytes())
        self.assertNotEqual(ink_accent(im,4).tobytes(),im.tobytes())
        self.assertNotEqual(ink_accent(im,3.9).tobytes(),ink_accent(im,4.1).tobytes())
    def test_audio_is_real_and_nonzero(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"sfx.wav";make_sfx(p,.1)
            with wave.open(str(p),"rb") as f:
                self.assertEqual(f.getnframes(),4800)
                self.assertTrue(any(f.readframes(4800)))
    def test_missing_frames_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,"not exact frame count"):compose(d,Path(d)/"poc.mp4")

class V82ProposalTests(unittest.TestCase):
    def template(self):
        return {"theme":"mystery","cast":[{"id":"probe","identity_anchor":"blue lens"}],
          "shots":[{"emotion":"curiosity","seconds":4,"subject":"probe","action":"opens sensors",
             "start_pose":"closed","end_pose":"open","purpose":"find signal","cast_ids":["probe"]},
             {"emotion":"revelation","seconds":6,"subject":"probe","action":"approaches glowing core",
             "start_pose":"near doorway","end_pose":"next to core","purpose":"reveal unknown",
             "cast_ids":["probe"],"ink_accent":True,"ink_reason":"visualizes signal ignition"}]}
    def test_emotion_driven_direction(self):
        from v82.design import propose
        p=propose(self.template());self.assertEqual(p["duration"],10)
        self.assertEqual(p["shots"][1]["transition"],"2d_ink_accent")
        self.assertNotEqual(p["shots"][0]["lens_mm"],p["shots"][1]["lens_mm"])
        self.assertFalse(p["publish_allowed"]);self.assertEqual(p["status"],"requires_new_creative_approval")
    def test_unmotivated_ink_rejected(self):
        from v82.design import propose
        p=self.template();p["shots"][1]["ink_reason"]=""
        with self.assertRaises(ValueError):propose(p)
    def test_unknown_character_rejected(self):
        from v82.design import propose
        p=self.template();p["shots"][0]["cast_ids"]=["unknown"]
        with self.assertRaises(ValueError):propose(p)
    def test_no_camera_only_plan(self):
        from v82.design import propose
        p=self.template();p["shots"][0]["end_pose"]="closed"
        with self.assertRaises(ValueError):propose(p)
