import copy, json, pathlib, shutil, subprocess, tempfile, unittest
from unittest.mock import patch
from PIL import Image
from factory.production import MODES, QUALITY, direction, validate_production, verify_quality
from factory.agents import creative_pipeline
from factory.providers import generation_requests
from factory.motion import requests, verify_clips, check_clip
from factory.orchestrate import plan, storyboard, verify_storyboard, build
from factory.animate import validate_spec
from factory.pipeline import digest
from factory.quality import audio_diagnostics
from renderer.cinematic_reel import transition_frame
import test_integrations

def production(e, mode, route="blender"):
    return {"mode":mode,"reason":"original character acting", "cast":[
        {"id":"wanderer","design":"original indigo traveler","wardrobe":"long coat","identity_anchor":"silver clasp"}],
        "shots":[{"beat":s["beat"],"route":route,"performance":"character","cast_ids":["wanderer"],
        "acting":"reach then hesitate", "expression":"eyes widen", "blocking":"step left",
        "environment_motion":"coat trails", "framing":"medium", "lens_mm":45,
        "camera_move":"track sideways", "light_design":"warm rim light", "vfx":"none",
        "transition_execution":"cut on action", "continuity_anchor":"silver clasp stays visible"} for s in e["motion"]["shots"]]}

class ProductionTests(unittest.TestCase):
    def setUp(self):
        fixture=test_integrations.TestIntegrations();fixture.setUp()
        self.fixture=fixture
    def make(self, mode="hybrid_anime"):
        def fake(stage,system,data):
            if stage=="production":
                self.assertEqual(data["requested_mode"],mode)
                return production(data["episode"],mode)
            return self.fixture.fake(stage,system,data)
        return creative_pipeline(self.fixture.topic,fake,mode)
    def test_all_modes_and_handoffs(self):
        for mode in MODES:
            with self.subTest(mode=mode):
                result=self.make(mode);e=result["episode"];p=result["plan"]
                self.assertTrue(validate_production(e))
                self.assertIn("anime-production-director.md",p["direction_file_hashes"])
                g=generation_requests(p)
                self.assertEqual(g["production_mode"],mode)
                self.assertIn("silver clasp",g["image"]["shots"][0]["prompt"])
                q=requests(e,p["plan_sha256"],"fixture")
                self.assertEqual(q["clips"][0]["production"]["mode"],mode)
                self.assertIn("eyes widen",q["clips"][0]["motion_prompt"])
                self.assertFalse(q["publish_allowed"])
    def test_invalid_shot_plan(self):
        e=self.make()["episode"]
        for field,value in [("cast_ids",["stranger"]),("lens_mm",500),("acting",""),("route","unknown")]:
            bad=copy.deepcopy(e);bad["production"]["shots"][0][field]=value
            with self.assertRaises(ValueError):validate_production(bad)
        bad=copy.deepcopy(e);bad["production"]["shots"].pop()
        with self.assertRaises(ValueError):validate_production(bad)
    def test_storyboard_and_mode_change_invalidate_approval(self):
        e=self.make()["episode"];p=plan(e)["plan_sha256"]
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d);stills=root/"stills";stills.mkdir()
            for s in e["motion"]["shots"]:Image.new("RGB",(180,320),(100,90,120)).save(stills/f"beat-{s['beat']:02d}.png")
            out=root/"story"
            with self.assertRaises(ValueError):storyboard(e,stills,"wrong",out)
            s=storyboard(e,stills,p,out);token=s["storyboard_sha256"]
            self.assertEqual(s["frames"][0]["production_direction"]["mode"],"hybrid_anime")
            self.assertEqual(verify_storyboard(e,stills,out,token,p),token)
            changed=copy.deepcopy(e);changed["production"]["mode"]="anime_2d"
            with self.assertRaises(ValueError):verify_storyboard(changed,stills,out,token,plan(changed)["plan_sha256"])
            with patch("factory.orchestrate.subprocess.run") as render:
                with self.assertRaises(ValueError):build(e,stills,None,{},p,root/"out.mp4",storyboard_dir=out,gate2="wrong")
                render.assert_not_called()
    def test_human_quality_required(self):
        e=self.make()["episode"];s=e["production"]["shots"][0]
        row={"beat":s["beat"],"production_mode":"hybrid_anime","route":"blender","producer":"fixture",
             "quality_notes":"fixture only", "quality_reviews":{k:"pass" for k in QUALITY}}
        verify_quality(e,row)
        for k in QUALITY:
            bad=copy.deepcopy(row);bad["quality_reviews"][k]="pending"
            with self.assertRaises(ValueError):verify_quality(e,bad)
        row["route"]="artist_animation"
        with self.assertRaises(ValueError):verify_quality(e,row)
    def test_blender_rig_face_optics_and_rejections(self):
        d=direction(self.make("anime_3d")["episode"],1)
        spec={"duration":2,"production_mode":"anime_3d","tracks":[
            {"kind":"bone","object":"Rig","target":"arm","keys":[{"time":0,"rotation_euler":[0,0,0]},{"time":2,"rotation_euler":[1,0,0]}]},
            {"kind":"shape_key","object":"Face","target":"Blink","keys":[{"time":0,"value":0},{"time":2,"value":1}]},
            {"kind":"camera","object":"Cam","keys":[{"time":0,"lens":35},{"time":2,"lens":50}]}],
            "toon_materials":[{"name":"Coat","colors":[[0.1,0.2,0.3],[0.5,0.6,0.7]]}]}
        self.assertTrue(validate_spec(spec,2,d))
        bad=copy.deepcopy(spec);bad["tracks"]=bad["tracks"][2:]
        with self.assertRaises(ValueError):validate_spec(bad,2,d)
        bad=copy.deepcopy(spec);bad["tracks"][1]["keys"][1]["value"]=2
        with self.assertRaises(ValueError):validate_spec(bad,2,d)
        bad=copy.deepcopy(spec);bad["tracks"][0]["keys"][1]["time"]=.001
        with self.assertRaises(ValueError):validate_spec(bad,2,d)
    def test_transitions(self):
        a=Image.new("RGB",(8,8),(0,0,0));b=Image.new("RGB",(8,8),(200,100,50))
        self.assertEqual(transition_frame(b,a,"dissolve",0).getpixel((0,0)),(0,0,0))
        self.assertEqual(transition_frame(b,a,"dissolve",.3).getpixel((0,0)),(200,100,50))
        self.assertEqual(len(set(transition_frame(b,a,"color_reveal",0).getpixel((0,0)))),1)
        self.assertEqual(transition_frame(b,a,"match_cut",0).getpixel((0,0)),(200,100,50))
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"requires FFmpeg")
    def test_real_media_diagnostics(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d);silent=root/"silent.wav";signal=root/"signal.wav"
            for src,path in [("anullsrc=r=16000:cl=mono",silent),("anoisesrc=sample_rate=16000:amplitude=0.1",signal)]:
                subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",src,"-t","2",str(path)],check=True)
            with self.assertRaises(ValueError):audio_diagnostics(silent,2)
            self.assertGreater(audio_diagnostics(signal,2)["active_window_fraction"],.9)
            with self.assertRaises(ValueError):audio_diagnostics(signal,3)
            for src,success in [("color=black:s=180x320:r=30",False),("testsrc2=s=180x320:r=30",True)]:
                path=root/("moving.mp4" if success else "static.mp4")
                subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",src,"-t","2","-c:v","libx264","-threads","1",str(path)],check=True)
                if success:check_clip(path,2)
                else:
                    with self.assertRaises(ValueError):check_clip(path,2)
if __name__=="__main__":unittest.main()
