import json,unittest
from pathlib import Path
import numpy as np
from PIL import Image
from renderer.cinematic_reel import render_frame
class TestRender(unittest.TestCase):
    def test_dark_hook_and_all_beats(self):
        e=json.loads(Path('factory/episode.json').read_text())
        plates=[Image.new('RGB',(512,1024),(130,150,110)) for _ in range(3)]
        for b in e['beats']:
            im=render_frame(plates,e['beats'],(b['start']+b['end'])/2)
            self.assertEqual(im.size,(720,1280))
        dark=np.array(render_frame(plates,e['beats'],.5))[300:950].mean()
        revealed=np.array(render_frame(plates,e['beats'],2.1))[300:950].mean()
        self.assertLess(dark,revealed*.5)
