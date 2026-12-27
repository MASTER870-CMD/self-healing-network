import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "controller"))
import main


class Stop(Exception):
    pass


def simulate(pings, probes=()):
    steps = len(pings) + len(probes)
    with patch("main.ping", side_effect=pings), \
         patch("main.primary_ok", side_effect=probes), \
         patch("main.failover") as over, \
         patch("main.failback") as back, \
         patch("main.log"), \
         patch("main.time.sleep", side_effect=[None] * (steps - 1) + [Stop]):
        try:
            main.main()
        except Stop:
            pass
    return over.call_count, back.call_count


class ControllerTest(unittest.TestCase):
    def test_three_failures_trigger_failover(self):
        self.assertEqual(simulate([False] * 3), (1, 0))

    def test_short_glitch_is_ignored(self):
        self.assertEqual(simulate([False, False, True, False, False]), (0, 0))

    def test_stable_primary_triggers_failback(self):
        self.assertEqual(simulate([False] * 3, [True] * 5), (1, 1))

    def test_flapping_primary_stays_on_backup(self):
        probes = [True] * 4 + [False] + [True] * 4
        self.assertEqual(simulate([False] * 3, probes), (1, 0))


if __name__ == "__main__":
    unittest.main()
