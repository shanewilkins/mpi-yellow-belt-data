"""Regression checks for the Riverside smoke check's evidence boundaries."""

import json
import runpy
from datetime import date
from importlib.metadata import version
from pathlib import Path

import polars as pl
import pytest
from mpi_yellow_belt_data.resources import asset_file


@pytest.fixture(scope="module")
def journey():
    path = Path(__file__).resolve().parents[1] / "scripts" / "check_yb_journey.py"
    return runpy.run_path(str(path))


def test_cutoff_and_duplicate_events_preserve_one_row_per_referral(journey):
    order, cutoff, later = date(2025, 12, 28), date(2025, 12, 31), date(2026, 1, 2)
    referrals = pl.DataFrame(
        {"referral_id": ["known", "unresolved"], "order_date": [order, order]}
    ).lazy()
    events = pl.DataFrame(
        [
            ("known", "tied", order, cutoff, "admin_complete"),
            ("known", "first", order, order, "admin_complete"),
            ("known", "first", order, order, "admin_complete"),
            ("unresolved", "late", order, later, "admin_complete"),
        ],
        schema=[
            "referral_id",
            "event_id",
            "occurred_date",
            "recorded_date",
            "event_type",
        ],
        orient="row",
    ).lazy()
    select = journey["select_observations"]
    assert select(referrals, events, cutoff).select(
        "referral_id", "event_id"
    ).rows() == [
        ("known", "first"),
        ("unresolved", None),
    ]
    assert select(referrals, events, later)["event_id"].to_list() == ["first", "late"]
    with pytest.raises(pl.exceptions.ComputeError, match="1:1"):
        select(pl.concat([referrals, referrals]), events, cutoff)
    conflicting = events.with_columns(pl.lit("first").alias("event_id"))
    with pytest.raises(ValueError, match="distinct event IDs"):
        select(referrals, conflicting, cutoff)


def test_packet_retry_skip_and_unresolved_keep_route_denominators(journey):
    packets, attempts = (
        pl.read_csv(asset_file(f"docs/riverside/intake_packet/{filename}"))
        for filename in ("packets.csv", "packet_attempts.csv")
    )
    report = journey["packet_yield"](packets, attempts)
    assert report["eligible_packets"] == 8
    assert report["unresolved_packet_ids"] == ["OBS-08"]
    standard = report["routes"]["standard"]
    assert standard["stages"] == {
        "packet_check": {"first_pass": 4, "eligible": 6},
        "completion_verify": {"first_pass": 5, "eligible": 6},
    }
    assert standard["rolled_stage_yield"] == pytest.approx(5 / 9)
    assert standard["observed_end_to_end_first_pass"] == {"passed": 3, "eligible": 6}
    extra = report["routes"]["additional_verification"]
    assert extra["packet_ids"] == ["OBS-07"]
    assert extra["stages"]["additional_verify"] == {"first_pass": 1, "eligible": 1}
    invalid = attempts.with_columns(
        pl.when(pl.col("attempt_id") == "AT-01")
        .then(pl.lit("additional_verify"))
        .otherwise(pl.col("stage_id"))
        .alias("stage_id")
    )
    with pytest.raises(ValueError, match="ineligible"):
        journey["packet_yield"](packets, invalid)


def test_box3_requires_verified_model_revision_and_source(journey):
    projection_type = journey["ProcessProjection"]
    projection_data = {
        "process": {"id": "intake", "name": "Intake"},
        "nodes": [{"id": "administrative_completion", "kind": "task"}],
        "edges": [],
    }
    mapping = {"admin_complete": "administrative_completion"}

    def project(revision, step_mapping):
        return projection_type.from_flo_export(
            projection_data,
            source="fixture.flo",
            model_revision=revision,
            step_mapping=step_mapping,
        )

    with pytest.raises(journey["lss"].ValidationError, match="unknown step"):
        project("v1", {"admin_complete": "missing"})
    versions = {name: version(name) for name in ("flo-lang", "lss4py", "polars")}
    source_type = journey["SourceEvidence"]
    source = source_type("fixture.csv", "0" * 64)

    def report(revision, sources):
        return journey["evidence_report"](
            pl.DataFrame({"referral_id": ["one", "two"], "elapsed_days": [2, None]}),
            project(revision, mapping),
            sources,
            versions,
            date(2025, 12, 31),
        )

    saved = journey["EvidenceManifest"].from_json(report("v1", [source]).to_json())
    journey["verify_rerun"](saved, report("v1", [source]))
    with pytest.raises(ValueError, match="model revision"):
        journey["verify_rerun"](saved, report("v2", [source]))
    with pytest.raises(ValueError, match="sources"):
        journey["verify_rerun"](
            saved, report("v1", [source_type("fixture.csv", "1" * 64)])
        )
    assert (
        json.loads(saved.to_json())["evidence"]["annotations"][0]["step_id"]
        == mapping["admin_complete"]
    )
