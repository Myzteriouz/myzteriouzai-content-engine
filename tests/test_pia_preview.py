import unittest
from unittest.mock import patch
from pathlib import Path
from zero_cost.pia_preview import approved_beat, require_free_gpu, stabilize

try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = np = None


class PreviewPolicy(unittest.TestCase):
    def test_no_free_gpu_confirmation(self):
        with self.assertRaisesRegex(ValueError, "free Kaggle"):
            require_free_gpu(False)

    @patch("zero_cost.pia_preview.verify_jobs")
    def test_approval_mismatch(self, verify):
        verify.return_value = {"approved_packet_sha256": "expected", "jobs": [{"beat": 1}]}
        with self.assertRaisesRegex(ValueError, "approval checksum"):
            approved_beat(Path("."), "different", 1)

    @patch("zero_cost.pia_preview.verify_jobs")
    def test_missing_beat(self, verify):
        verify.return_value = {"approved_packet_sha256": "expected", "jobs": [{"beat": 1}]}
        with self.assertRaisesRegex(ValueError, "exactly one"):
            approved_beat(Path("."), "expected", 2)


@unittest.skipIf(cv2 is None, "optional OpenCV/NumPy diagnostic dependencies unavailable")
class ColorGate(unittest.TestCase):
    def test_static_rejected(self):
        data = np.zeros((4, 32, 32, 3), dtype=np.uint8)
        _, gate = stabilize(data)
        self.assertEqual(gate["corrected_status"], "rejected_quality")
        self.assertFalse(gate["publish_allowed"])
        self.assertFalse(gate["production_ready"])

    def test_motion_preserved_and_global_flicker_reduced(self):
        frames = []
        for i in range(4):
            f = np.full((64, 64, 3), 30 + i * 30, dtype=np.uint8)
            f[12:36, 8 + i * 7:32 + i * 7] = 100 + i * 30
            frames.append(f)
        fixed, gate = stabilize(np.stack(frames))
        self.assertTrue(np.array_equal(fixed[0], frames[0]))
        self.assertEqual(gate["raw_status"], "rejected_global_flicker")
        self.assertEqual(gate["corrected_status"], "experimental_preview_only")
        self.assertLess(gate["corrected_lab_luma_std"], gate["raw_lab_luma_std"] * 0.5)
        self.assertGreater(gate["interframe_rgb_mae"], 0.3)
        self.assertFalse(gate["production_ready"])

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            stabilize(np.zeros((1, 32, 32, 3), dtype=np.uint8))


if __name__ == "__main__":
    unittest.main()
