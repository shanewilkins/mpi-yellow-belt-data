#!/usr/bin/env python3
"""Rehearse the Riverside Yellow Belt evidence-to-model handoff."""

import argparse
import hashlib
import json
from datetime import date
from importlib.metadata import version
from math import prod
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

import flo
import lss4py as lss
import polars as pl
from flo.render import render_artifact
from lss4py.integration import (
    EvidenceManifest,
    MetricAnnotation,
    ProcessProjection,
    SourceEvidence,
)

from mpi_yellow_belt_data.catalog import sha256
from mpi_yellow_belt_data.reference.observations import select_observations
from mpi_yellow_belt_data.resources import asset_file
from mpi_yellow_belt_data.workspaces import prepare_archive

EXPECTED = {
    "RV2-0084573": ("EV00556572", 0),
    "RV2-0085607": ("EV00563340", 6),
    "RV2-0101211": (None, None),
}
STEP_MAPPING = {"admin_complete": "administrative_completion"}
ROUTE_STAGES = {
    "standard": ("packet_check", "completion_verify"),
    "additional_verification": (
        "packet_check",
        "additional_verify",
        "completion_verify",
    ),
}


def check_ap17(workspace: Path, cutoff: date) -> pl.DataFrame:
    """Keep each AP17 hand-check episode and its first visible completion row."""
    referrals = pl.scan_csv(
        workspace / "data/referrals.csv", try_parse_dates=True
    ).filter(
        pl.col("referral_id").is_in(list(EXPECTED)),
        pl.col("source_site") == "AP17",
        pl.col("specialty") == "neurology",
        pl.col("record_available_date") <= cutoff,
    )
    events = pl.scan_csv(workspace / "data/events.csv", try_parse_dates=True)
    observations = select_observations(referrals, events, cutoff)
    actual = {
        referral_id: (event_id, days)
        for referral_id, event_id, days in observations.select(
            "referral_id", "event_id", "elapsed_days"
        ).iter_rows()
    }
    if actual != EXPECTED:
        raise ValueError(f"AP17 hand checks differ from the expected records: {actual}")
    return observations


def check_intro_referral(workspace: Path, cutoff: date) -> tuple[str, int]:
    """Reproduce the introductory check separately from the AP17 cohort."""
    referrals = pl.scan_csv(
        workspace / "data/referrals.csv", try_parse_dates=True
    ).filter(
        pl.col("referral_id") == "RV2-0002006",
        pl.col("record_available_date") <= cutoff,
    )
    events = pl.scan_csv(workspace / "data/events.csv", try_parse_dates=True)
    result = select_observations(referrals, events, cutoff).select(
        "event_id", "elapsed_days"
    )
    if result.rows() != [("EV00013211", 2)]:
        raise ValueError("Introductory two-day referral check changed")
    return result.row(0)


def packet_yield(packets: pl.DataFrame, attempts: pl.DataFrame) -> dict:
    """Summarize the supplied practice routes among completed packets."""
    packet_ids = packets.select("packet_id", "route")
    records = attempts.join(packet_ids, on="packet_id", how="left", validate="m:1")
    if records["route"].null_count() or not set(packets["route"]).issubset(
        ROUTE_STAGES
    ):
        raise ValueError("Packet attempts need a known packet and route")
    if (
        records["attempt_id"].null_count()
        or records["attempt_id"].is_duplicated().any()
    ):
        raise ValueError("Packet attempt IDs must be present and unique")
    stages = {}
    for (packet, route, stage), rows in records.group_by(
        "packet_id", "route", "stage_id"
    ):
        outcomes = rows.sort("attempt")
        if stage not in ROUTE_STAGES[route]:
            raise ValueError(f"Stage {stage} is ineligible for {packet} on {route}")
        results = outcomes["result"].to_list()
        if outcomes["attempt"].to_list() != list(range(1, len(results) + 1)):
            raise ValueError(
                f"Attempt numbers for {packet}/{stage} must start at one and be consecutive"
            )
        if set(results[:-1]) - {"return"} or results[-1] not in {"pass", "return"}:
            raise ValueError(f"Invalid retry history for {packet}/{stage}")
        stages[packet, stage] = results
    completed = packets.filter(pl.col("completed_local").is_not_null())
    summaries = {}
    for route, eligible_stages in ROUTE_STAGES.items():
        ids = sorted(completed.filter(pl.col("route") == route)["packet_id"])
        if not ids:
            continue
        first_pass = {stage: 0 for stage in eligible_stages}
        end_to_end = 0
        for packet in ids:
            histories = [stages.get((packet, stage), []) for stage in eligible_stages]
            if any(not history or history[-1] != "pass" for history in histories):
                raise ValueError(
                    f"Completed packet {packet} lacks a required stage pass"
                )
            passed = [history[0] == "pass" for history in histories]
            for stage, first in zip(eligible_stages, passed, strict=True):
                first_pass[stage] += first
            end_to_end += all(passed)
        summaries[route] = {
            "packet_ids": ids,
            "stages": {
                stage: {"first_pass": count, "eligible": len(ids)}
                for stage, count in first_pass.items()
            },
            "rolled_stage_yield": prod(
                count / len(ids) for count in first_pass.values()
            ),
            "observed_end_to_end_first_pass": {
                "passed": end_to_end,
                "eligible": len(ids),
            },
        }
    return {
        "eligible_packets": packets.height,
        "unresolved_packet_ids": sorted(
            packets.filter(pl.col("completed_local").is_null())["packet_id"]
        ),
        "routes": summaries,
    }


def check_model(flo_version: str) -> tuple[ProcessProjection, Path, dict[str, str]]:
    """Validate, render and round-trip the worked model through public APIs."""
    path = asset_file("models/riverside/riverside-intake.flo")
    source = path.read_text(encoding="utf-8")
    invalid = source.replace("target: intake_scope_end", "target: missing_step", 1)
    rejected = flo.validate(invalid, source_path=path.name)
    if rejected.ok or "missing_step" not in str(rejected.report.as_dict()):
        raise ValueError("FLO did not diagnose the broken transition target")

    validated = flo.validate(source, source_path=path.name)
    if not validated.ok:
        raise ValueError(validated.report.as_dict())
    rendered_views = {
        "swimlane": {
            "layout_width": "7.5in",
            "layout_height": "10in",
            "typography_scale": 0.75,
        },
        "sppm": {
            "no_header": True,
            "no_footer": True,
            "layout_width": "7.5in",
            "layout_height": "10in",
            "layout_spacing": "compact",
            "sppm_label_density": "compact",
        },
    }
    views = {}
    for diagram, options in rendered_views.items():
        artifact = render_artifact(
            validated.value,
            {
                "diagram": diagram,
                "orientation": "tb",
                "theme": "print",
                "layout_fit": "fit-strict",
                **options,
            },
        )
        root = ElementTree.fromstring(artifact.content)
        if (
            artifact.diagnostic_report.error_count
            or root.get("data-flo-diagram") != diagram
            or not any(
                elem.get("data-node-id") == STEP_MAPPING["admin_complete"]
                for elem in root.iter()
            )
        ):
            raise ValueError(f"Riverside {diagram} render failed its artifact check")

        views[f"{diagram}.svg"] = artifact.content

    exported = flo.export(source, source_path=path.name)
    if not exported.ok or exported.value is None:
        raise ValueError(exported.report.as_dict())
    payload = json.loads(exported.value)
    projection = ProcessProjection.from_flo_export(
        payload,
        source=path.name,
        model_revision=payload["process"]["version"],
        step_mapping=STEP_MAPPING,
        flo_version=flo_version,
    )
    restored = ProcessProjection.from_json(projection.to_json())
    edges = restored.to_dict()["export"]["edges"]
    if restored.resolve_activity("admin_complete") != STEP_MAPPING["admin_complete"]:
        raise ValueError("The portable projection lost the completion mapping")
    if not any(
        edge["source"] == "supply_documents"
        and edge["target"] == "review_packet"
        and "rework" in edge
        for edge in edges
    ):
        raise ValueError("The portable projection lost the AP17 rework edge")
    return restored, path, views


def evidence_report(
    observations: pl.DataFrame,
    projection: ProcessProjection,
    sources: list[SourceEvidence],
    versions: dict[str, str],
    cutoff: date,
) -> EvidenceManifest:
    """Save the elapsed-time summary and its endpoint link independently of the map."""
    step = projection.resolve_activity("admin_complete")
    (summary,) = lss.describe(
        observations.with_columns(pl.lit(step).alias("step_id")),
        column="elapsed_days",
        group_by="step_id",
        unit="calendar days",
        missing="omit",
    )
    return EvidenceManifest.create(
        process=projection,
        sources=sources,
        cohort=f"Three AP17 neurology hand checks visible by {cutoff}; unresolved retained",
        included_case_ids=observations["referral_id"].to_list(),
        exclusions=[],
        timezone_policy="Source dates; calendar-day subtraction with no time of day",
        observation_order="Referral ID; earliest visible occurrence, recording date, event ID",
        software_versions=versions,
        results={"order_to_administrative_completion": summary},
        annotations=[MetricAnnotation("order_to_administrative_completion", step)],
    )


def verify_rerun(saved: EvidenceManifest, regenerated: EvidenceManifest) -> None:
    """Check substantive evidence while allowing the analysis timestamp to change."""
    prior = saved.to_dict()["evidence"]
    current = regenerated.to_dict()["evidence"]
    if prior["process"] != current["process"]:
        raise ValueError(
            "Saved Box 3 model revision or projection differs from this run"
        )
    for result in (*prior["results"].values(), *current["results"].values()):
        result["provenance"].pop("created_at")
    if prior != current:
        raise ValueError(
            "Saved Box 3 sources, selection or results differ from this run"
        )


def write_box3(
    output: Path,
    observations_csv: str,
    evidence: EvidenceManifest,
    views: dict[str, str],
) -> None:
    """Write the reviewable example with a labeled A3 evidence reference."""
    output.mkdir(parents=True)
    (output / "box3-observations.csv").write_text(observations_csv, encoding="utf-8")
    (output / "box3-evidence.json").write_text(evidence.to_json(), encoding="utf-8")
    for filename, svg in views.items():
        (output / filename).write_text(svg, encoding="utf-8")
    (output / "box3.md").write_text(
        "# Box 3 — What is happening now?\n\n"
        "Three AP17 neurology hand checks yielded two recorded completions "
        "(0 and 6 calendar days) and one unresolved referral. The mean among "
        "the two completed observations is 3 calendar days.\n\n"
        "The interval runs from referral order to the first visible administrative "
        "completion. The link to the administrative completion step identifies the "
        "endpoint. No hands-on task time was measured in these records.\n\n"
        "[Source-linked observation table](box3-observations.csv) · "
        "[Evidence and model revision](box3-evidence.json) · [SPPM](sppm.svg) · "
        "[Swimlane](swimlane.svg)\n",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Pinned riverside-initial.zip")
    parser.add_argument("--output", type=Path, help="New directory for Box 3 artifacts")
    parser.add_argument(
        "--verify", type=Path, help="Saved box3-evidence.json to compare"
    )
    args = parser.parse_args()
    versions = {name: version(name) for name in ("flo-lang", "lss4py", "polars")}

    with TemporaryDirectory(prefix="riverside-yb-") as directory:
        workspace = prepare_archive(args.archive, Path(directory) / "initial")
        evidence = json.loads((workspace / "evidence.json").read_text(encoding="utf-8"))
        cutoff = date.fromisoformat(evidence["as_of"])
        observations = check_ap17(workspace, cutoff)
        intro_event_id, intro_elapsed_days = check_intro_referral(workspace, cutoff)
    summary = lss.describe(observations, column="elapsed_days", unit="calendar days")
    if (summary.total, summary.count, summary.missing, summary.mean) != (3, 2, 1, 3.0):
        raise ValueError(f"Unexpected AP17 descriptive result: {summary}")
    projection, model, views = check_model(versions["flo-lang"])
    observations_csv = observations.with_columns(
        pl.lit(projection.resolve_activity("admin_complete")).alias("endpoint_step_id")
    ).write_csv()
    sources = [
        SourceEvidence("riverside-initial.zip", sha256(args.archive)),
        SourceEvidence(model.name, sha256(model)),
        SourceEvidence(
            "box3-observations.csv",
            hashlib.sha256(observations_csv.encode()).hexdigest(),
        ),
    ]
    manifest = evidence_report(observations, projection, sources, versions, cutoff)
    packet_root = "docs/riverside/intake_packet/"
    yields = packet_yield(
        pl.read_csv(asset_file(packet_root + "packets.csv")),
        pl.read_csv(asset_file(packet_root + "packet_attempts.csv")),
    )
    if args.verify:
        saved = EvidenceManifest.from_json(args.verify.read_text(encoding="utf-8"))
        verify_rerun(saved, manifest)
        saved.verify_sources(
            {
                "riverside-initial.zip": args.archive.read_bytes(),
                model.name: model.read_bytes(),
                "box3-observations.csv": args.verify.with_name(
                    "box3-observations.csv"
                ).read_bytes(),
            }
        )
    if args.output:
        write_box3(args.output, observations_csv, manifest, views)
    print(
        json.dumps(
            {
                "status": "passed",
                "versions": versions,
                "dataset_version": evidence["version"],
                "release": evidence["release"],
                "cutoff": cutoff.isoformat(),
                "introductory_hand_check": {
                    "referral_id": "RV2-0002006",
                    "event_id": intro_event_id,
                    "elapsed_days": intro_elapsed_days,
                },
                "ap17_hand_checks": observations.to_dicts(),
                "practice_packet_yield": yields,
                "completed": summary.count,
                "unresolved": summary.missing,
                "mean_elapsed_days_among_completed": summary.mean,
                "rendered_views": ["swimlane", "sppm"],
                "step_mapping": STEP_MAPPING,
                "projection_sha256": projection.digest,
            },
            indent=2,
            default=str,
        )
    )


if __name__ == "__main__":
    main()
