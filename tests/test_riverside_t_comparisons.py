"""Independently check the constructed studies and their input guards."""

import math
import runpy
import statistics
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import polars as pl
import pytest
from scipy.stats import t


@pytest.fixture(scope="module")
def app():
    source = (
        Path(__file__).resolve().parents[1]
        / "notebooks/experiments/riverside_t_comparisons.py"
    )
    return runpy.run_path(str(source))["app"]


@pytest.fixture(scope="module")
def cells(app):
    _, definitions = app.run()
    return definitions


def test_pairing_and_counterbalance(cells):
    evidence = cells["evidence"]
    paired = evidence["records"]["paired"]
    ids = {row["match_id"] for row in paired}
    assert len(ids) == 12
    period_one = Counter(
        (row["view"], row["packet"]) for row in paired if row["period"] == 1
    )
    assert set(period_one.values()) == {3}
    assert len(period_one) == 4
    for match_id in ids:
        pair = [row for row in paired if row["match_id"] == match_id]
        assert {row["view"] for row in pair} == {"current", "checklist"}
        assert {row["packet"] for row in pair} == {"P-A", "P-B"}
        assert {row["period"] for row in pair} == {1, 2}
    independent = evidence["records"]["independent"]
    assert len({row["coordinator_id"] for row in independent}) == 18
    assert all(
        row["incorrect"] == row["unfinished"] == row["excluded"] == 0
        for row in evidence["lookup_quality"]
    )


def test_t_statistics_and_intervals_match_reference_arithmetic(cells):
    evidence = cells["evidence"]
    times = [row["seconds"] for row in evidence["records"]["one_sample"]]
    differences = [row["savings_seconds"] for row in evidence["paired_differences"]]
    independent = evidence["records"]["independent"]
    current, checklist = (
        [row["seconds"] for row in independent if row["view"] == view]
        for view in ("current", "checklist")
    )
    v_current, v_checklist = (
        statistics.variance(group) / len(group) for group in (current, checklist)
    )
    welch_df = (v_current + v_checklist) ** 2 / (
        v_current**2 / (len(current) - 1) + v_checklist**2 / (len(checklist) - 1)
    )
    reference = {
        "Paired": (
            statistics.mean(differences),
            statistics.stdev(differences) / math.sqrt(len(differences)),
            len(differences) - 1,
        ),
        "One sample": (
            statistics.mean(times) - 120,
            statistics.stdev(times) / math.sqrt(len(times)),
            len(times) - 1,
        ),
        "Independent (Welch)": (
            statistics.mean(current) - statistics.mean(checklist),
            math.sqrt(v_current + v_checklist),
            welch_df,
        ),
    }
    for row in evidence["comparisons"]:
        effect, se, df = reference[row["design"]]
        t_value = effect / se
        half_width = t.ppf(0.975, df) * se
        assert row["df"] == pytest.approx(df)
        assert row["effect_seconds"] == pytest.approx(effect)
        assert row["t"] == pytest.approx(t_value)
        assert row["p_value"] == pytest.approx(2 * t.sf(abs(t_value), df))
        assert row["ci_low_seconds"] == pytest.approx(effect - half_width)
        assert row["ci_high_seconds"] == pytest.approx(effect + half_width)
    paired = evidence["comparisons"][0]
    assert paired["ci_low_seconds"] > 0
    assert paired["ci_low_seconds"] < 20 < paired["ci_high_seconds"]


def test_invalid_lookup_records_require_review(cells):
    pair = cells["paired_lookup"]
    with pytest.raises(ValueError, match="incorrect or unfinished"):
        cells["match_pairs"](pair.with_columns(pl.lit("unfinished").alias("outcome")))
    with pytest.raises(ValueError, match="one row per declared view"):
        cells["match_pairs"](pl.concat([pair, pair.head(1)]))
    with pytest.raises(ValueError, match="both lookup times"):
        cells["match_pairs"](pair.slice(1))
    with pytest.raises(ValueError, match="finite, varying"):
        cells["finite_variable"]([2, 2], "Paired differences")


def test_precision_example_holds_variability_fixed(app, cells):
    baseline = cells["evidence"]["precision_example"]
    _, larger = app.run(defs={"sample_size": SimpleNamespace(value=24)})
    comparison = larger["evidence"]["precision_example"]
    assert comparison["assumed_sd_seconds"] == baseline["assumed_sd_seconds"] == 12
    assert comparison["half_width_seconds"] < baseline["half_width_seconds"]
