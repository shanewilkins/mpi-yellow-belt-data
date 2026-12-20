"""Verify the monitoring workbook against independent chart calculations."""

import hashlib
import json
import runpy
from io import BytesIO
from math import sqrt
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

import polars as pl
import pytest

NOTEBOOK = (
    Path(__file__).resolve().parents[1]
    / "notebooks"
    / "experiments"
    / "riverside_monitoring.py"
)


@pytest.fixture(scope="module")
def monitoring():
    _, workbook = runpy.run_path(str(NOTEBOOK))["app"].run()
    return workbook


def test_xbar_and_range_match_raw_lookups(monitoring):
    baseline = [f"S{index:02}" for index in range(1, 11)]
    assert monitoring["lookup_baseline_ids"] == baseline
    groups = {
        group["point_id"][0]: group["seconds"].to_list()
        for group in monitoring["lookup_records"].partition_by("point_id")
    }
    center = mean(mean(groups[point]) for point in baseline)
    spread = mean(max(groups[point]) - min(groups[point]) for point in baseline)
    xbar = monitoring["xbar"]
    ranges = monitoring["ranges"]
    for average, span in zip(
        xbar.iter_rows(named=True), ranges.iter_rows(named=True), strict=True
    ):
        assert average["point_id"] == span["point_id"]
        times = groups[average["point_id"]]
        assert (
            average["lcl"],
            average["center_line"],
            average["ucl"],
        ) == pytest.approx((center - 0.577 * spread, center, center + 0.577 * spread))
        assert (span["lcl"], span["center_line"], span["ucl"]) == pytest.approx(
            (0, spread, 2.115 * spread)
        )
        if None in times:
            assert average["value"] is span["value"] is None
            assert average["signal"] is span["signal"] is None
        else:
            assert average["value"] == pytest.approx(mean(times))
            assert span["value"] == max(times) - min(times)
    assert xbar.filter(pl.col("signal"))["point_id"].to_list() == ["S12"]
    assert ranges.filter(pl.col("signal"))["point_id"].to_list() == ["S13"]


def test_p_chart_uses_frozen_pooled_rate_and_weekly_denominators(monitoring):
    baseline = [f"W{index:02}" for index in range(1, 11)]
    assert monitoring["proportion_baseline_ids"] == baseline
    inputs = monitoring["handoff_records"].rows(named=True)
    earlier = [row for row in inputs if row["point_id"] in baseline]
    center = sum(row["on_time"] for row in earlier) / sum(
        row["mature_evaluable"] for row in earlier
    )
    points = monitoring["proportion"]
    for row, point in zip(inputs, points.iter_rows(named=True), strict=True):
        assert point["point_id"] == row["point_id"]
        assert point["center_line"] == pytest.approx(center)
        count = row["mature_evaluable"]
        if count:
            sigma = sqrt(center * (1 - center) / count)
            assert point["value"] == pytest.approx(row["on_time"] / count)
            assert point["lcl"] == pytest.approx(max(0, center - 3 * sigma))
            assert point["ucl"] == pytest.approx(min(1, center + 3 * sigma))
        else:
            assert point["value"] is point["lcl"] is point["ucl"] is None
            assert point["signal"] is None
    assert points.filter(pl.col("signal"))["point_id"].to_list() == ["W12"]


def test_late_outcomes_cannot_move_the_baselines(monitoring):
    lookup = monitoring["lookup_records"].with_columns(
        pl.when(pl.col("phase") == "II")
        .then(pl.col("seconds") + 1000)
        .otherwise(pl.col("seconds"))
        .alias("seconds")
    )
    handoff = monitoring["handoff_records"].with_columns(
        pl.when(pl.col("phase") == "II")
        .then(pl.col("mature_evaluable"))
        .otherwise(pl.col("on_time"))
        .alias("on_time")
    )
    xbar, ranges, _ = monitoring["calculate_xbar_r"](lookup)
    proportion, _ = monitoring["calculate_p"](handoff)
    for name, changed in (
        ("xbar", xbar),
        ("ranges", ranges),
        ("proportion", proportion),
    ):
        columns = ["point_id", "lcl", "center_line", "ucl"]
        assert monitoring[name].select(columns).equals(changed.select(columns))
    with pytest.raises(ValueError, match="must reconcile"):
        monitoring["calculate_p"](
            handoff.with_columns((pl.col("eligible") + 1).alias("eligible"))
        )


def test_only_values_strictly_outside_the_limits_signal(monitoring):
    points = pl.DataFrame(
        {"value": [0.9, 1.0, 2.0, 2.1, None], "lcl": [1.0] * 5, "ucl": [2.0] * 5}
    )
    assert monitoring["flags"](points)["signal"].to_list() == [
        True,
        False,
        False,
        True,
        None,
    ]


def test_export_hashes_cover_inputs_points_and_svg_charts(monitoring):
    with ZipFile(BytesIO(monitoring["evidence_zip"])) as archive:
        manifest = json.loads(archive.read("evidence.json"))
        hashes = manifest["artifact_sha256"]
        assert set(hashes) == {
            "handoff-proportion.svg",
            "handoff-week-inputs.csv",
            "lookup-records.csv",
            "proportion-points.csv",
            "range-points.csv",
            "xbar-points.csv",
            "xbar-range.svg",
        }
        assert set(archive.namelist()) == set(hashes) | {"evidence.json"}
        for name, expected in hashes.items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == expected
