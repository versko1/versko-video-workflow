import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import wave
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import workflow as wf

EXAMPLE = ROOT / "examples" / "lantern" / "plan.json"

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.base = json.loads(EXAMPLE.read_text())

    def check_mutation(self, mutation):
        plan = copy.deepcopy(self.base)
        mutation(plan)
        with TemporaryDirectory() as d:
            file = Path(d) / "plan.json"
            file.write_text(json.dumps(plan))
            return wf.load_plan(file)

    def test_demo_plan(self):
        plan = wf.load_plan(EXAMPLE)
        self.assertEqual(plan["duration"], 8)
        self.assertEqual(plan["format"], "vertical")

    def test_caption_overlap(self):
        with self.assertRaisesRegex(wf.PlanError, "non-overlapping"):
            self.check_mutation(lambda p: p["captions"][1].update(start=2.0))

    def test_caption_injection_as_new_line_rejected(self):
        with self.assertRaisesRegex(wf.PlanError, "one line"):
            self.check_mutation(lambda p: p["captions"][0].update(text="first\nsecond"))

    def test_effect_cannot_spill(self):
        with self.assertRaisesRegex(wf.PlanError, "extends beyond"):
            self.check_mutation(lambda p: p["effects"][0].update(at=7.99))

    def test_unknown_effect(self):
        with self.assertRaisesRegex(wf.PlanError, "unknown effect"):
            self.check_mutation(lambda p: p["effects"][0].update(kind="other"))

    def test_frame_alignment(self):
        with self.assertRaisesRegex(wf.PlanError, "whole number of frames"):
            self.check_mutation(lambda p: p.update(duration=8.01))

    def test_timed_srt_and_synth(self):
        with TemporaryDirectory() as d:
            d = Path(d)
            wf.write_srt(self.base["captions"], d / "out.srt")
            self.assertIn("00:00:00,120 --> 00:00:02,750", (d / "out.srt").read_text())
            wf.write_effects(self.base["effects"], 8, d / "test.wav")
            with wave.open(str(d / "test.wav"), "rb") as f:
                self.assertEqual(f.getnframes(), 8 * wf.SAMPLE_RATE)
                self.assertTrue(any(f.readframes(f.getnframes())))

if __name__ == "__main__":
    unittest.main()
