"""Riverside Box 3 summary tables and displays from the initial extract."""

import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    import hashlib
    import json
    from datetime import date
    from importlib.metadata import version
    from io import BytesIO
    from pathlib import Path
    from xml.etree import ElementTree
    from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

    import flo
    import lss4py as lss
    import marimo as mo
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
    import numpy as np
    import polars as pl
    from lss4py.integration import ProcessProjection
    from matplotlib.ticker import PercentFormatter

    from mpi_yellow_belt_data.reference.observations import select_observations
    from mpi_yellow_belt_data.resources import asset_file
    from mpi_yellow_belt_data.workspaces import verify_workspace

    return (
        BytesIO,
        ElementTree,
        Path,
        PercentFormatter,
        ProcessProjection,
        ZIP_DEFLATED,
        ZipFile,
        ZipInfo,
        asset_file,
        date,
        flo,
        hashlib,
        json,
        lss,
        mdates,
        mo,
        np,
        pl,
        plt,
        select_observations,
        verify_workspace,
        version,
    )


@app.cell
def _(Path, mo):
    workspace_arg = mo.cli_args().get("workspace")
    mo.stop(
        not isinstance(workspace_arg, str) or not workspace_arg,
        mo.md(
            "Prepare the pinned Riverside initial archive, then reopen this notebook "
            "with `-- -workspace /path/to/prepared/initial`."
        ),
    )
    assert isinstance(workspace_arg, str)
    workspace = Path(workspace_arg)
    return (workspace,)


@app.cell
def _(asset_file, date, json, verify_workspace, workspace):
    identity = verify_workspace(workspace)
    stages = json.loads(
        asset_file("releases/riverside/learner-stages.json").read_text()
    )
    evidence = json.loads((workspace / "evidence.json").read_text())
    cutoff = date(2025, 12, 31)
    if (
        identity.release != "initial"
        or identity.dataset_version != stages["dataset_version"]
        or identity.parent_manifest_sha256 != stages["parent_manifest_sha256"]
        or evidence["as_of"] != cutoff.isoformat()
    ):
        raise ValueError(
            "Use the pinned Riverside initial workspace through 2025-12-31."
        )
    return cutoff, identity


@app.cell
def _(ElementTree, ProcessProjection, asset_file, flo, json, mo, version):
    model_scope = "Worked example: AP17 affiliated-primary-care referrals to neurology"
    model = asset_file("models/riverside/riverside-intake.flo")
    source = model.read_text(encoding="utf-8")
    exported = flo.export(source, source_path=model.name)
    if not exported.ok or exported.value is None:
        raise ValueError(exported.report.as_dict())

    payload = json.loads(exported.value)
    supplied_export = asset_file("models/riverside/riverside-intake.json")
    if json.loads(supplied_export.read_text(encoding="utf-8")) != payload:
        raise ValueError(
            "Regenerate the Riverside canonical JSON for the supplied model."
        )

    event_type = "admin_complete"
    revision = payload["process"]["version"]
    projection = ProcessProjection.from_flo_export(
        payload,
        source=model.name,
        model_revision=revision,
        step_mapping={event_type: "administrative_completion"},
        flo_version=version("flo-lang"),
    )
    endpoint_step_id = projection.resolve_activity(event_type)
    model_files = {
        f"model/{model.name}": model.read_bytes(),
        "model/riverside-intake.json": exported.value.encode("utf-8"),
        "model/process-projection.json": projection.to_json().encode("utf-8"),
    }
    for diagram, model_svg_name in (
        ("sppm", "riverside-intake.svg"),
        ("swimlane", "riverside-intake-swimlane.svg"),
    ):
        model_svg = asset_file(f"models/riverside/{model_svg_name}").read_bytes()
        root = ElementTree.fromstring(model_svg)
        if root.get("data-flo-diagram") != diagram or not any(
            node.get("data-node-id") == endpoint_step_id for node in root.iter()
        ):
            raise ValueError(f"The Riverside {diagram} SVG is missing the mapped step.")
        model_files[f"model/{model_svg_name}"] = model_svg

    model_reference = {
        "scope": model_scope,
        "process_id": payload["process"]["id"],
        "revision": revision,
        "step_mapping": {event_type: endpoint_step_id},
        "projection_sha256": projection.digest,
        "projection_path": "model/process-projection.json",
    }
    mo.md(f"""
    **FLO endpoint.** The recorded `{event_type}` event maps to
    `{endpoint_step_id}` in Riverside intake model revision {revision}.

    **{model_scope}.** The map illustrates the administrative-completion
    endpoint. The statistics below cover eligible referrals across all
    specialties. The elapsed interval describes the referral episode in
    calendar days.
    """)
    return endpoint_step_id, model_files, model_reference


@app.cell
def _(cutoff, date, endpoint_step_id, mo, pl, select_observations, workspace):
    cohort_start = date(2025, 1, 1)
    cohort_stop = date(2025, 12, 1)
    cohort = (
        "New referrals ordered January through November 2025 and visible at "
        "the December 31 initial cutoff"
    )
    boundary = (
        "Referral order to first administrative completion occurrence visible at cutoff"
    )
    referrals = pl.scan_csv(workspace / "data/referrals.csv", try_parse_dates=True)
    eligible = referrals.filter(
        pl.col("inherited") == 0,
        pl.col("order_date") >= cohort_start,
        pl.col("order_date") < cohort_stop,
        pl.col("record_available_date") <= cutoff,
    ).select("referral_id", "order_date", "specialty")
    events = pl.scan_csv(workspace / "data/events.csv", try_parse_dates=True)
    observations = (
        select_observations(eligible, events, cutoff)
        .join(
            eligible.select("referral_id", "specialty").collect(),
            on="referral_id",
            how="left",
            validate="1:1",
            maintain_order="left",
        )
        .with_columns(pl.lit(endpoint_step_id).alias("endpoint_step_id"))
    )
    mo.md(f"""
    # Box 3 · Administrative completion and complaint themes

    **Cohort.** {cohort}, across all specialties. This order window leaves at
    least 31 calendar days to the extract cutoff. Each referral is one observation.

    **Measure.** Elapsed calendar days from order to the earliest
    administrative completion occurrence among records available at cutoff.
    Unresolved referrals stay in the cohort counts. Elapsed summaries
    describe referrals with a visible completion.
    """)
    return boundary, cohort, cohort_start, cohort_stop, observations


@app.cell
def _(boundary, cohort, lss, mo, observations, pl):
    options = {
        "column": "elapsed_days",
        "percentiles": (25, 75, 90),
        "percentile_method": "linear",
        "ddof": 1,
        "missing": "omit",
        "unit": "calendar days",
        "clock": "calendar days",
        "boundary": boundary,
        "cohort": cohort,
    }
    pooled = lss.describe(observations, **options)
    strata = lss.describe(observations, group_by="specialty", **options)
    summary_table = pl.DataFrame(
        [
            {
                "specialty": result.group_keys.get("specialty", "All specialties"),
                "eligible": result.total,
                "with_recorded_completion": result.count,
                "unresolved": result.missing,
                "mean_days": result.mean,
                "sample_sd_days": result.std,
                "q1_days": (result.percentiles or {}).get("p25"),
                "median_days": result.median,
                "q3_days": (result.percentiles or {}).get("p75"),
                "p90_days": (result.percentiles or {}).get("p90"),
            }
            for result in [
                pooled,
                *sorted(strata, key=lambda item: item.group_keys["specialty"]),
            ]
        ]
    )
    mo.vstack(
        [
            mo.md(
                "## Pooled and specialty summaries\n"
                f"**{pooled.total:,} eligible referrals**, **{pooled.count:,} with recorded "
                f"completion**, **{pooled.missing:,} unresolved**. "
                "Quartiles and P90 use linear interpolation. The standard deviation is "
                "the sample SD. Compare unresolved counts before interpreting differences "
                "between specialties."
            ),
            mo.ui.table(summary_table, selection=None),
        ]
    )
    return (summary_table,)


@app.cell
def _(cohort, lss, mo, np, observations, pl, plt):
    profile = lss.distribution_profile(
        observations,
        column="elapsed_days",
        key_column="referral_id",
        missing="omit",
        unit="calendar days",
        cohort=cohort,
    )
    # Center each bin on a whole day so integer measurements do not create artificial gaps.
    edges = np.arange(profile.values.min(), profile.values.max() + 2) - 0.5
    counts, _ = np.histogram(profile.values, bins=edges)
    histogram_table = pl.DataFrame(
        {
            "left_edge_days": edges[:-1],
            "right_edge_days": edges[1:],
            "referrals": counts,
        }
    )
    histogram, ax_hist = plt.subplots(figsize=(8, 4), layout="constrained")
    ax_hist.stairs(counts, edges, fill=True, color="#256373")
    ax_hist.set_xticks(range(0, int(edges[-1]) + 1, 2))
    ax_hist.set(
        title=f"Order to recorded administrative completion · {profile.count:,} referrals",
        xlabel="Elapsed calendar days",
        ylabel="Referrals with recorded completion",
    )
    mo.vstack([mo.md("## Distribution of elapsed time"), mo.as_html(histogram)])
    return histogram, histogram_table


@app.cell
def _(mdates, mo, observations, pl, plt):
    monthly_table = (
        observations.with_columns(
            pl.col("order_date").dt.truncate("1mo").alias("order_month")
        )
        .group_by("order_month")
        .agg(
            pl.len().alias("eligible"),
            pl.col("elapsed_days").count().alias("with_recorded_completion"),
            pl.col("elapsed_days").null_count().alias("unresolved"),
            pl.col("elapsed_days").median().alias("median_days"),
        )
        .sort("order_month")
    )
    trend, ax_trend = plt.subplots(figsize=(8, 4), layout="constrained")
    ax_trend.plot(
        monthly_table["order_month"].to_list(),
        monthly_table["median_days"].to_list(),
        marker="o",
        color="#256373",
    )
    ax_trend.xaxis.set_major_locator(mdates.MonthLocator())
    ax_trend.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax_trend.set(
        title="Median elapsed time among recorded completions",
        xlabel="Referral order month, 2025",
        ylabel="Median calendar days",
        ylim=(0, None),
    )
    mo.vstack(
        [
            mo.md(
                "## Time order\n"
                "Group by order month and read the recorded-completion and unresolved "
                "counts alongside the median. The extract gives newer orders less time "
                "to accrue a completion."
            ),
            mo.as_html(trend),
            mo.ui.table(monthly_table, selection=None),
        ]
    )
    return monthly_table, trend


@app.cell
def _(PercentFormatter, cutoff, mo, pl, plt, workspace):
    complaint_rows = (
        pl.read_csv(workspace / "data/complaints.csv", try_parse_dates=True)
        .filter(pl.col("received_date") <= cutoff)
        .select("complaint_id", "referral_id", "received_date", "theme")
        .sort("complaint_id")
    )
    denominator = complaint_rows.height
    pareto_table = (
        complaint_rows.with_columns(pl.col("theme").fill_null("Unspecified"))
        .group_by("theme")
        .len(name="complaints")
        .sort(["complaints", "theme"], descending=[True, False])
        .with_columns(
            denominator=pl.lit(denominator),
            share=pl.col("complaints") / denominator,
            cumulative_share=pl.col("complaints").cum_sum() / denominator,
        )
    )
    pareto, ax_count = plt.subplots(figsize=(8, 4), layout="constrained")
    positions = list(range(pareto_table.height))
    ax_count.bar(positions, pareto_table["complaints"].to_list(), color="#256373")
    ax_count.set_xticks(
        positions, [theme.replace("_", " ") for theme in pareto_table["theme"]]
    )
    ax_count.set(
        title=f"Complaint themes in the initial extract · {denominator:,} records",
        ylabel="Complaint records",
    )
    ax_share = ax_count.twinx()
    ax_share.plot(
        positions,
        pareto_table["cumulative_share"].to_list(),
        color="#a44628",
        marker="o",
    )
    ax_share.set(ylim=(0, 1.05), ylabel="Cumulative share of records")
    ax_share.yaxis.set_major_formatter(PercentFormatter(xmax=1.0))
    mo.vstack(
        [
            mo.md(
                "## Complaint Pareto\n"
                "The denominator is all complaint records received by the initial cutoff. "
                "A single referral can contribute several records. This view asks which "
                "themes appear most often in the recorded complaints. "
                f"The most frequent theme accounts for {pareto_table['share'][0]:.1%} "
                f"of records and the least frequent accounts for {pareto_table['share'][-1]:.1%}."
            ),
            mo.as_html(pareto),
            mo.ui.table(pareto_table, selection=None),
        ]
    )
    return complaint_rows, pareto, pareto_table


@app.cell
def _(mo, observations, pl, plt):
    daily_volume = (
        observations.group_by("order_date")
        .agg(
            pl.len().alias("eligible"),
            pl.col("elapsed_days").count().alias("recorded_completion"),
            pl.col("elapsed_days").mean().alias("observed_mean_days"),
        )
        .with_columns(
            unresolved=pl.col("eligible") - pl.col("recorded_completion"),
            completion_share=pl.col("recorded_completion") / pl.col("eligible"),
            day_type=pl.when(pl.col("order_date").dt.weekday() >= 6)
            .then(pl.lit("Weekend"))
            .otherwise(pl.lit("Weekday")),
        )
        .sort("order_date")
    )
    plotted_days = daily_volume.filter(pl.col("observed_mean_days").is_not_null())
    volume_scatter, volume_axis = plt.subplots(figsize=(8, 4.8), layout="constrained")
    for day_type, color, marker in (
        ("Weekday", "#256373", "o"),
        ("Weekend", "#a35228", "^"),
    ):
        points_for_day_type = plotted_days.filter(pl.col("day_type") == day_type)
        volume_axis.scatter(
            points_for_day_type["eligible"],
            points_for_day_type["observed_mean_days"],
            label=day_type,
            color=color,
            marker=marker,
            alpha=0.7,
            s=23,
            linewidths=0,
        )
    volume_axis.legend(title="Order date")
    volume_axis.set(
        title="Daily referral volume and observed completion time",
        xlabel="Eligible referrals ordered that day",
        ylabel="Mean elapsed time among recorded completions (calendar days)",
    )
    volume_axis.grid(axis="y", alpha=0.2)
    mo.vstack(
        [
            mo.md("""
            ## Daily volume and observed completion time

            Each point pairs the number of eligible referrals ordered on a date
            with the mean elapsed days for that date's recorded completions.
            Days without a recorded completion remain in the table with a blank
            mean and no plotted point.

            Compare the pooled pattern with the pattern within each day type.
            Check the completion share in the table before drawing a conclusion.
            Day type, referral mix, and missing follow-up can affect the
            comparison. The plot cannot establish what caused the delays.
            """),
            mo.as_html(volume_scatter),
            mo.accordion(
                {
                    "Inspect daily counts and means": mo.ui.table(
                        daily_volume, selection=None
                    )
                }
            ),
        ]
    )
    return daily_volume, volume_scatter


@app.cell
def _(
    BytesIO,
    ZIP_DEFLATED,
    ZipFile,
    ZipInfo,
    boundary,
    cohort,
    cohort_start,
    cohort_stop,
    complaint_rows,
    cutoff,
    daily_volume,
    endpoint_step_id,
    hashlib,
    histogram,
    histogram_table,
    identity,
    json,
    mo,
    model_files,
    model_reference,
    monthly_table,
    observations,
    pareto,
    pareto_table,
    plt,
    summary_table,
    trend,
    version,
    volume_scatter,
):
    files = {
        f"{name}.csv": table.write_csv().encode("utf-8")
        for name, table in {
            "referrals": observations,
            "summary": summary_table,
            "histogram": histogram_table,
            "order-month": monthly_table,
            "daily-volume": daily_volume,
            "complaint-records": complaint_rows,
            "complaint-pareto": pareto_table,
        }.items()
    }
    files.update(model_files)
    for figure_name, figure in {
        "histogram": histogram,
        "order-month": trend,
        "daily-volume-scatter": volume_scatter,
        "complaint-pareto": pareto,
    }.items():
        svg = BytesIO()
        with plt.rc_context({"svg.hashsalt": "riverside-box3", "svg.fonttype": "none"}):
            figure.savefig(svg, format="svg", metadata={"Date": None})
        files[f"{figure_name}.svg"] = svg.getvalue()
    pooled_summary = summary_table.row(0, named=True)
    files["box3.md"] = f"""# A3 Box 3 · Recorded administrative completion

{cohort}, across all specialties. As of {cutoff}, **{pooled_summary["eligible"]:,}**
referrals were eligible, **{pooled_summary["with_recorded_completion"]:,}** had a
visible completion, and **{pooled_summary["unresolved"]:,}** remained unresolved. The interval
runs from order to the occurrence of the first visible administrative
completion. Elapsed-time summaries use referrals with a visible completion.

**{model_reference["scope"]}.** Revision {model_reference["revision"]} supplies
the illustrative `{endpoint_step_id}` endpoint for `admin_complete`. The
broader cohort summary covers all specialties. The interval measures calendar
days for a referral episode.

- [Referral observations and completion event IDs](referrals.csv)
- [Pooled and specialty summary](summary.csv)
- [Evidence manifest](evidence.json) · [FLO projection](model/process-projection.json)
- [SPPM](model/riverside-intake.svg) · [Swimlane](model/riverside-intake-swimlane.svg)
""".encode()
    manifest = {
        "dataset_version": identity.dataset_version,
        "release": identity.release,
        "as_of": cutoff.isoformat(),
        "parent_manifest_sha256": identity.parent_manifest_sha256,
        "source_sha256": {
            path: identity.input_sha256[path]
            for path in ("data/referrals.csv", "data/events.csv", "data/complaints.csv")
        },
        "cohort": cohort,
        "cohort_counts": {
            name: pooled_summary[name]
            for name in ("eligible", "with_recorded_completion", "unresolved")
        },
        "process_model": model_reference,
        "order_date_start": cohort_start.isoformat(),
        "order_date_end_exclusive": cohort_stop.isoformat(),
        "boundary": boundary,
        "measurement_unit": "calendar days",
        "percentile_method": "linear",
        "sd_ddof": 1,
        "histogram_bin_rule": "One bin per calendar day, centered on the integer day",
        "daily_volume_scatter": {
            "unit": "One referral order date",
            "x": "Eligible referrals ordered that day",
            "y": "Mean elapsed calendar days among recorded completions ordered that day",
            "strata": "Monday–Friday and Saturday–Sunday by order date",
            "coverage": "Days with zero recorded completions stay in the table with a blank mean",
        },
        "complaint_denominator": "All complaint records received by the initial cutoff",
        "software_versions": {
            name: version(name)
            for name in (
                "flo-lang",
                "lss4py",
                "polars",
                "numpy",
                "matplotlib",
                "marimo",
            )
        },
        "artifact_sha256": {
            name: hashlib.sha256(data).hexdigest() for name, data in files.items()
        },
    }
    files["evidence.json"] = json.dumps(manifest, indent=2).encode("utf-8")
    bundle = BytesIO()
    with ZipFile(bundle, "w") as archive:
        for filename, data in files.items():
            archive.writestr(ZipInfo(filename), data, compress_type=ZIP_DEFLATED)
    evidence_zip = bundle.getvalue()
    mo.download(
        evidence_zip,
        filename="riverside-box3-displays.zip",
        label="Download Box 3 evidence, charts, and maps",
    )
    return (evidence_zip,)


if __name__ == "__main__":
    app.run()
