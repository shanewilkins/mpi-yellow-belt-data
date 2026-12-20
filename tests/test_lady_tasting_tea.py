"""Verify the course notebook's exact result and replay its exported simulations."""

import math
import runpy
from pathlib import Path

import numpy as np
import pytest


@pytest.fixture(scope="module")
def evidence():
    notebook = (
        Path(__file__).resolve().parents[1]
        / "notebooks/experiments/lady_tasting_tea.py"
    )
    _, definitions = runpy.run_path(str(notebook))["app"].run()
    return definitions["evidence"]


def test_exact_distribution_matches_combinatorics(evidence):
    counts = [math.comb(4, k) * math.comb(4, 4 - k) for k in range(5)]
    assert counts == [1, 16, 36, 16, 1]
    assert [row["assignments"] for row in evidence["score_counts"]] == counts
    assert evidence["exact"] == {"tail_hits": 1, "assignments": 70, "tail": 1 / 70}
    assert (
        len({tuple(row["milk_first_labels"]) for row in evidence["assignments"]}) == 70
    )


def test_seeded_draws_replay_and_checkpoint_estimates_reconcile(evidence):
    scores = {row["assignment_id"]: row["score"] for row in evidence["assignments"]}
    runs = evidence["simulation"]["runs"]
    for run in runs:
        ids = run["sampled_assignment_ids"]
        replay = np.random.Generator(np.random.PCG64(run["seed"]))
        assert ids == (replay.integers(0, len(scores), size=len(ids)) + 1).tolist()
        for checkpoint in run["checkpoints"]:
            n = checkpoint["draws"]
            hits = sum(
                scores[assignment] >= evidence["observed_score"]
                for assignment in ids[:n]
            )
            assert (checkpoint["tail_hits"], checkpoint["estimate"]) == (hits, hits / n)
    assert runs[0]["sampled_assignment_ids"] != runs[1]["sampled_assignment_ids"]


def test_standard_normal_tail(evidence):
    example = evidence["standard_normal_example"]
    assert example["upper_tail"] == pytest.approx(math.erfc(1 / math.sqrt(2)) / 2)
    assert example["lower_tail"] + example["upper_tail"] == pytest.approx(1)
