import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from voiceops.config import AgentProfile, load_profile
from voiceops.runtime import build_agent_script
from voiceops.telemetry import SessionTelemetry


class VoiceOpsTests(unittest.TestCase):
    def test_sample_profile_loads_and_generates(self):
        sample = Path(__file__).resolve().parents[1] / "profiles" / "support_agent.json"
        prof = load_profile(sample)
        self.assertEqual(prof.preset, "balanced")
        code = build_agent_script(sample)
        self.assertIn("VoiceOpsAgent", code)
        self.assertIn("AgentServer", code)

    def test_invalid_profile_caught(self):
        bad = AgentProfile(name="", greeting="hi", instructions="", preset="nope", max_turn_latency_ms=10)
        errs = bad.validate()
        self.assertGreaterEqual(len(errs), 4)

    def test_telemetry_percentiles_and_sla(self):
        tel = SessionTelemetry("test", sla_ms=1000)
        tel.record(100, 200, 150)   # 450
        tel.record(200, 400, 200)   # 800
        tel.record(300, 500, 350)   # 1150 (breach)
        s = tel.summary()
        self.assertEqual(s["turns"], 3)
        self.assertEqual(s["sla_breaches"], 1)
        self.assertAlmostEqual(s["max_ms"], 1150.0)
        with tempfile.TemporaryDirectory() as tmp:
            out = tel.export_json(Path(tmp) / "tel.json")
            self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["turns"], 3)


if __name__ == "__main__":
    unittest.main()
