import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / ".agents/skills/solo/scripts/load.py"


def run(*options, visits=10000, seconds=300, dynamic=10):
    args = ["--visits", visits, "--seconds", seconds, "--dynamic", dynamic, *options]
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                          text=True, capture_output=True)


class LoadTests(unittest.TestCase):
    def estimate(self, *args, **kwargs):
        response = run(*args, **kwargs)
        self.assertEqual(response.returncode, 0, response.stderr)
        return json.loads(response.stdout)

    def test_event_at_daily_limit(self):
        data = self.estimate("--daily-limit", 100000, "--burst", 3, "--kb", 20)
        self.assertEqual(data["dynamic_requests"], 100000)
        self.assertAlmostEqual(data["average_rps"], 333.3333333333)
        self.assertAlmostEqual(data["scenario_burst_rps"], 1000)
        self.assertEqual(data["event_response_mb"], 2000)
        self.assertEqual((data["daily_remaining"], data["daily_overage"]), (0, 0))

    def test_decimal_inputs_no_assumed_quota(self):
        data = self.estimate("--kb", 0.5, "--burst", 1.5, seconds=100)
        self.assertEqual(data["scenario_burst_rps"], 1500)
        self.assertEqual(data["event_response_mb"], 50)
        self.assertNotIn("daily_remaining", data)
        self.assertNotIn("daily_overage", data)

    def test_overage_includes_prior_usage(self):
        data = self.estimate("--daily-limit", 100000, "--used", 482)
        self.assertEqual((data["daily_remaining"], data["daily_overage"]), (0, 482))

    def test_static_only(self):
        data = self.estimate("--kb", 20, "--daily-limit", 50, "--used", 3, dynamic=0)
        self.assertEqual(data.pop("daily_remaining"), 47)
        self.assertTrue(all(v == 0 for v in data.values()))

    def test_invalid_inputs(self):
        for options in [("--dynamic", -1), ("--dynamic", "0.5"), ("--seconds", 0),
                        ("--visits", 0), ("--kb", -1), ("--kb", "nan"),
                        ("--burst", 0.9), ("--burst", "inf"), ("--burst", "1e308"),
                        ("--daily-limit", -1), ("--used", -2), ("--used", 2)]:
            with self.subTest(options=options):
                response = run(*options)
                self.assertEqual(response.returncode, 2)
                self.assertEqual(response.stdout, "")
                self.assertNotIn("Traceback", response.stderr)


if __name__ == "__main__":
    unittest.main()
