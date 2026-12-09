"""Book 5's real-tool track: runs only with POLICYDESK_REAL=1 and an Ollama server, so `make check` stays offline."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@unittest.skipUnless(os.environ.get("POLICYDESK_REAL") == "1", "set POLICYDESK_REAL=1 with Ollama and qwen2.5:3b")
class TestTokenMix(unittest.TestCase):
    def test_bangla_costs_more_than_twice_english_and_the_lab_uses_the_measured_ratio(self) -> None:
        from ch03 import deeper
        from real.run_token_mix import main
        r = main()
        self.assertGreater(r["question_ratio"]["bangla"], 2.0)
        lo, hi = deeper.TOKENS["bangla"]
        self.assertAlmostEqual((lo + hi) / sum(deeper.TOKENS["english"]), r["question_ratio"]["bangla"], places=1)


@unittest.skipUnless(os.environ.get("POLICYDESK_REAL") == "1", "set POLICYDESK_REAL=1 (reads labs/real/measured_noisy_neighbour.json)")
class TestNoisyNeighbour(unittest.TestCase):
    def test_fair_queueing_protects_the_small_tenant_and_costs_the_batch_little(self) -> None:
        import json
        m = json.loads((Path(__file__).with_name("measured_noisy_neighbour.json")).read_text(encoding="utf-8"))
        fifo, fair = m["runs"]
        self.assertGreater(fifo["ledgerline p95 wait s"], 10 * fair["ledgerline p95 wait s"])
        self.assertLess(fair["meghdut batch done at s"], 1.2 * fifo["meghdut batch done at s"])


if __name__ == "__main__":
    unittest.main()
