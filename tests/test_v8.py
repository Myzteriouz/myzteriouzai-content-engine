import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from v8.engine import recommend, packet, fingerprint, render, inventory
from v8.scene import DEFAULT, state, validate
from factory.motion import check_clip

class V8Tests(unittest.TestCase):
    def test_legacy_laptop_routing(self):
        h={"ram_gib":8,"cuda_vram_gib":0,"executables":dict(ffmpeg="ffmpeg",ffprobe="ffprobe",blender="blender",godot="godot",node="node"),"desktop":True,"three_dependencies":True,"pillow":True}
        self.assertEqual(recommend(h),"flat2d")
        self.assertEqual(recommend(h,"3d"),"blender")
        self.assertIsNone(recommend(h,"ai"))
        h["executables"]["ffmpeg"]=None
        self.assertIsNone(recommend(h))
    def test_scene_validation(self):
        self.assertNotEqual(state(0)["x"],state(1)["x"])
        for bad in (dict(duration=float("nan")),dict(width=200),dict(template="remote"),dict(palette="invalid")):
            with self.assertRaises(ValueError):validate({**DEFAULT,**bad})
    def test_exact_scene_and_route_binding(self):
        e={"beats":[{"start":0,"end":3}],"production":{"mode":"anime_2d","cast":[],"shots":[{"beat":1,"route":"artist_animation","cast_ids":[]}]}}
        a=packet(e,"story","plan",1,"flat2d",DEFAULT)
        b=packet(e,"story","plan",1,"flat2d",{**DEFAULT,"palette":"amber"})
        self.assertNotEqual(fingerprint(a),fingerprint(b))
        self.assertFalse(a["publish_allowed"])
        self.assertEqual(a["budget_inr"],0)
        with self.assertRaises(ValueError):packet(e,"story","plan",1,"blender",DEFAULT)
        with self.assertRaises(ValueError):packet(e,"story","plan",1,"flat2d",{**DEFAULT,"duration":1})
    def test_production_requires_gate(self):
        from argparse import Namespace
        from v8.engine import shot
        with patch("v8.engine.gated",side_effect=ValueError("Gate 1 missing")),patch("v8.engine.render") as r:
            with self.assertRaises(ValueError):shot(Namespace())
            r.assert_not_called()
    def test_actual_cpu_animation(self):
        h=inventory()
        if not h["executables"]["ffmpeg"] or not h["executables"]["ffprobe"]:self.skipTest("FFmpeg required")
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"motion.mp4"
            receipt=render("flat2d",{**DEFAULT,"duration":1,"width":180,"height":320,"fps":12},out)
            self.assertEqual(receipt["technical_motion_check"],"pass")
            self.assertFalse(receipt["publish_allowed"])
            check_clip(out,1)
            with self.assertRaises(ValueError):render("flat2d",DEFAULT,out)
    def test_static_video_rejected(self):
        import subprocess
        if not inventory()["executables"]["ffmpeg"]:self.skipTest("FFmpeg required")
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"static.mp4"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=black:s=180x320:d=1","-c:v","libx264","-pix_fmt","yuv420p",str(path)],check=True)
            with self.assertRaises(ValueError):check_clip(path,1)
