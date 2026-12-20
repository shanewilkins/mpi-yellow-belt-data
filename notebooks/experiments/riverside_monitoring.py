"""Interpret supplied X-bar/R and p charts for two constructed Riverside examples."""

import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    import hashlib
    import json
    from importlib.metadata import version
    from io import BytesIO
    from math import sqrt
    from platform import python_version
    from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

    import marimo as mo
    import matplotlib.pyplot as plt
    import polars as pl
    from matplotlib.ticker import PercentFormatter

    return (
        BytesIO,
        PercentFormatter,
        ZIP_DEFLATED,
        ZipFile,
        ZipInfo,
        hashlib,
        json,
        mo,
        pl,
        plt,
        python_version,
        sqrt,
        version,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    # Riverside · Interpret supplied control charts

    These are **two constructed teaching examples**. Read the charts and
    describe what you would investigate. Each uses earlier Phase I observations
    as the baseline and later Phase II observations for follow-up. The short
    Phase I series are supplied for practice reading the charts.

    A point strictly below its lower control limit or above its upper limit
    signals. This exercise uses that one rule. Check the range chart before
    interpreting the subgroup means. A signal is a reason to investigate the
    process and the records.
    """)
    return


@app.cell
def _(pl):
    # Each session has five comparable practice lookups under the same conditions,
    # with one lookup per coordinator in the session.
    lookup_sessions = (
        (103, 108, 110, 112, 117),
        (102, 106, 108, 111, 113),
        (104, 108, 111, 114, 118),
        (104, 107, 109, 110, 115),
        (103, 106, 109, 111, 115),
        (105, 109, 112, 114, 118),
        (102, 105, 107, 110, 115),
        (104, 107, 110, 113, 115),
        (103, 106, 109, 111, 114),
        (104, 108, 111, 113, 117),
        (103, 109, 110, 112, 116),
        (90, 93, 96, 99, 103),
        (89, 101, 109, 119, 130),
        (104, 108, None, 112, 117),
        (102, 108, 109, 113, 116),
    )
    lookup_records = pl.DataFrame(
        [
            {
                "order": order,
                "point_id": f"S{order:02d}",
                "phase": "I" if order <= 10 else "II",
                "lookup_id": f"S{order:02d}-{slot}",
                "seconds": seconds,
            }
            for order, times in enumerate(lookup_sessions, 1)
            for slot, seconds in enumerate(times, 1)
        ]
    )

    # Counts are mature/evaluable, on time, pending and insufficient evidence.
    handoff_weeks = (
        (80, 45, 6, 3),
        (110, 64, 8, 5),
        (95, 53, 5, 4),
        (140, 84, 9, 4),
        (70, 42, 5, 2),
        (130, 75, 9, 6),
        (75, 45, 6, 3),
        (160, 94, 10, 5),
        (105, 62, 7, 5),
        (120, 68, 9, 4),
        (90, 55, 7, 3),
        (150, 116, 8, 4),
        (55, 39, 9, 5),
        (0, 0, 15, 8),
        (125, 74, 9, 4),
    )
    handoff_records = pl.DataFrame(
        [
            {
                "order": order,
                "point_id": f"W{order:02d}",
                "phase": "I" if order <= 10 else "II",
                "eligible": evaluable + pending + insufficient,
                "mature_evaluable": evaluable,
                "on_time": on_time,
                "pending": pending,
                "insufficient_evidence": insufficient,
            }
            for order, (evaluable, on_time, pending, insufficient) in enumerate(
                handoff_weeks, 1
            )
        ]
    )
    return handoff_records, lookup_records


@app.cell
def _(pl, sqrt):
    xbar_r_constants = {"n": 5, "A2": 0.577, "D3": 0.0, "D4": 2.115}

    def ordered_points(points):
        ordered = points.sort("order")
        if (
            ordered["order"].is_duplicated().any()
            or ordered["point_id"].is_duplicated().any()
        ):
            raise ValueError("Chart points need unique order and point IDs.")
        phases = ordered["phase"].to_list()
        if phases != sorted(phases) or set(phases) != {"I", "II"}:
            raise ValueError("Supply Phase I points before the Phase II follow-up.")
        return ordered

    def flags(points):
        return points.with_columns(
            (
                (pl.col("value") < pl.col("lcl")) | (pl.col("value") > pl.col("ucl"))
            ).alias("signal")
        )

    def calculate_xbar_r(records):
        n = xbar_r_constants["n"]
        if records["lookup_id"].is_duplicated().any():
            raise ValueError("Lookup IDs must be unique.")
        if records.filter(
            pl.col("seconds").is_not_null()
            & (~pl.col("seconds").is_finite() | (pl.col("seconds") <= 0))
        ).height:
            raise ValueError("Recorded lookup times must be positive and finite.")
        grouped = ordered_points(
            records.group_by("order", "point_id", "phase").agg(
                pl.len().alias("slots"),
                pl.col("seconds").count().alias("observed"),
                pl.col("seconds").mean().alias("subgroup_mean"),
                (pl.col("seconds").max() - pl.col("seconds").min()).alias(
                    "subgroup_range"
                ),
            )
        )
        if grouped.filter(pl.col("slots") > n).height:
            raise ValueError("A subgroup has more than the five planned lookups.")
        grouped = grouped.with_columns(
            pl.when(pl.col("observed") == n)
            .then(pl.col(column))
            .otherwise(None)
            .alias(column)
            for column in ("subgroup_mean", "subgroup_range")
        )
        baseline = grouped.filter(pl.col("phase") == "I", pl.col("observed") == n)
        if baseline.height < 2:
            raise ValueError(
                "Supply at least two complete Phase I subgroups for the worked calculation."
            )
        center = float(baseline["subgroup_mean"].mean())
        average_range = float(baseline["subgroup_range"].mean())
        if average_range <= 0:
            raise ValueError(
                "The X-bar/R baseline requires positive within-subgroup spread."
            )
        width = xbar_r_constants["A2"] * average_range
        cols = ["order", "point_id", "phase", "slots", "observed"]
        xbar = flags(
            grouped.select(*cols, pl.col("subgroup_mean").alias("value")).with_columns(
                lcl=pl.lit(center - width),
                center_line=pl.lit(center),
                ucl=pl.lit(center + width),
            )
        )
        ranges = flags(
            grouped.select(*cols, pl.col("subgroup_range").alias("value")).with_columns(
                lcl=pl.lit(xbar_r_constants["D3"] * average_range),
                center_line=pl.lit(average_range),
                ucl=pl.lit(xbar_r_constants["D4"] * average_range),
            )
        )
        return xbar, ranges, baseline["point_id"].to_list()

    def calculate_p(records):
        ordered = ordered_points(records)
        count_columns = (
            "eligible",
            "mature_evaluable",
            "on_time",
            "pending",
            "insufficient_evidence",
        )
        for name in count_columns:
            if (
                not ordered.schema[name].is_integer()
                or ordered[name].null_count()
                or (ordered[name] < 0).any()
            ):
                raise ValueError(f"{name} must contain nonnegative integer counts.")
        if ordered.filter(
            (pl.col("on_time") > pl.col("mature_evaluable"))
            | (
                pl.col("eligible")
                != (
                    pl.col("mature_evaluable")
                    + pl.col("pending")
                    + pl.col("insufficient_evidence")
                )
            )
        ).height:
            raise ValueError(
                "Weekly eligible, on-time, and coverage counts must reconcile."
            )
        baseline = ordered.filter(
            pl.col("phase") == "I", pl.col("mature_evaluable") > 0
        )
        if baseline.height < 2:
            raise ValueError(
                "Supply at least two evaluable Phase I weeks for the worked calculation."
            )
        p0 = baseline["on_time"].sum() / baseline["mature_evaluable"].sum()
        if not 0 < p0 < 1:
            raise ValueError("The Phase I proportion must be between zero and one.")
        points = []
        for row in ordered.iter_rows(named=True):
            size = row["mature_evaluable"]
            width = 3 * sqrt(p0 * (1 - p0) / size) if size else None
            points.append(
                {
                    **row,
                    "value": row["on_time"] / size if size else None,
                    "lcl": max(0.0, p0 - width) if width is not None else None,
                    "center_line": p0,
                    "ucl": min(1.0, p0 + width) if width is not None else None,
                }
            )
        return flags(pl.DataFrame(points)), baseline["point_id"].to_list()

    return calculate_p, calculate_xbar_r, xbar_r_constants


@app.cell
def _(calculate_p, calculate_xbar_r, handoff_records, lookup_records):
    xbar, ranges, lookup_baseline_ids = calculate_xbar_r(lookup_records)
    proportion, proportion_baseline_ids = calculate_p(handoff_records)
    return lookup_baseline_ids, proportion, proportion_baseline_ids, ranges, xbar


@app.cell
def _(PercentFormatter, plt, proportion, ranges, xbar):
    def draw(axis, points, title, unit, *, fraction=False):
        ordered = points["order"].to_list()
        axis.plot(
            ordered, points["value"].to_list(), "o-", color="#256373", label="Observed"
        )
        axis.plot(
            ordered,
            points["center_line"].to_list(),
            color="#434752",
            label="Baseline center",
        )
        for column in ("lcl", "ucl"):
            axis.plot(
                ordered,
                points[column].to_list(),
                "--",
                color="#848890",
                label="Control limits" if column == "ucl" else None,
            )
        signals = points.filter(points["signal"].fill_null(False))
        axis.scatter(
            signals["order"].to_list(),
            signals["value"].to_list(),
            color="#b94727",
            zorder=4,
            label="Outside limits",
        )
        first_followup = points.filter(points["phase"] == "II")["order"][0]
        axis.axvline(
            first_followup - 0.5,
            color="#575761",
            linestyle=":",
            label="Phase II begins",
        )
        axis.set(title=title, ylabel=unit)
        axis.set_xticks(ordered, points["point_id"].to_list(), rotation=35)
        if fraction:
            axis.yaxis.set_major_formatter(PercentFormatter(xmax=1.0))

    xr_figure, xr_axes = plt.subplots(2, 1, figsize=(9, 6), layout="constrained")
    draw(xr_axes[0], xbar, "X-bar · average lookup time within a session", "Seconds")
    draw(xr_axes[1], ranges, "R · range of lookup times within a session", "Seconds")
    xr_axes[0].legend(
        loc="upper center", bbox_to_anchor=(0.5, 1.28), ncol=5, fontsize=8
    )
    xr_axes[1].set_xlabel("Ordered lookup sessions")

    p_figure, p_axis = plt.subplots(figsize=(9, 4), layout="constrained")
    draw(
        p_axis,
        proportion,
        "p chart · clinical reviews recorded on time",
        "Share on time",
        fraction=True,
    )
    p_axis.set_xlabel("Ordered referral handoff weeks")
    p_axis.set_ylim(0, 1)
    p_axis.legend(loc="upper center", bbox_to_anchor=(0.5, 1.22), ncol=5, fontsize=8)
    return p_figure, xr_figure


@app.cell
def _(lookup_records, mo, ranges, xbar, xr_figure):
    mo.vstack(
        [
            mo.md("""
        ## Lookup time · X-bar and R

        Each session plans five lookups under comparable conditions, one per
        coordinator. X-bar shows the average and R shows the largest minus
        smallest time. The Phase I means and ranges set the limits for both
        phases. A session with fewer than five recorded times leaves a gap on
        both panels.

        1. Find a session where the average signals and the range stays inside.
        2. Find a session where the range signals. What would you check before
           interpreting the mean?
        3. Find the missing lookup and explain what the chart shows.
        """),
            mo.as_html(xr_figure),
            mo.accordion(
                {
                    "Inspect X-bar points and limits": mo.ui.table(
                        xbar, selection=None
                    ),
                    "Inspect R points and limits": mo.ui.table(ranges, selection=None),
                    "Inspect source lookup IDs and times": mo.ui.table(
                        lookup_records, selection=None
                    ),
                    "Instructor check": mo.md(
                        "S12 signals on X-bar and stays inside the R limits. S13 signals on R, "
                        "so check task comparability and measurement conditions before "
                        "interpreting its mean. S14 has four recorded times and leaves a gap on each panel."
                    ),
                }
            ),
        ]
    )
    return


@app.cell
def _(mo, p_figure, proportion):
    mo.vstack(
        [
            mo.md("""
        ## Handoff follow-up · p chart

        The fixture groups synthetic referrals by the week of administrative
        completion. The lesson counts a first clinical review as on time when
        it was recorded within **two calendar days** of that completion. The
        denominator includes referrals whose follow-up makes the outcome
        evaluable. The table retains pending and insufficient-evidence counts.

        The baseline center uses all on-time cases divided by all evaluable cases
        in Phase I. The limits use that center and each week's denominator.
        Compare two weeks with different denominators. Which has wider limits,
        and why? Find the week with zero evaluable referrals.

        The actual Riverside pilot involved selected sites and a later period.
        Interpreting its follow-up requires a confirmed operational threshold,
        comparable coverage and attention to implementation and workload.
        """),
            mo.as_html(p_figure),
            mo.accordion(
                {
                    "Inspect weekly numerators, denominators and limits": mo.ui.table(
                        proportion, selection=None
                    ),
                    "Instructor check": mo.md(
                        "W12 signals above its limit. W13 has fewer evaluable cases and wider "
                        "limits, so its elevated proportion stays inside. W14 has zero "
                        "evaluable cases, giving a gap with no point or point-specific limits."
                    ),
                }
            ),
        ]
    )
    return


@app.cell
def _(
    BytesIO,
    ZIP_DEFLATED,
    ZipFile,
    ZipInfo,
    handoff_records,
    hashlib,
    json,
    lookup_baseline_ids,
    lookup_records,
    mo,
    p_figure,
    plt,
    proportion,
    proportion_baseline_ids,
    python_version,
    ranges,
    version,
    xbar,
    xbar_r_constants,
    xr_figure,
):
    files = {
        f"{name}.csv": table.write_csv().encode("utf-8")
        for name, table in {
            "lookup-records": lookup_records,
            "handoff-week-inputs": handoff_records,
            "xbar-points": xbar,
            "range-points": ranges,
            "proportion-points": proportion,
        }.items()
    }
    with plt.rc_context(
        {"svg.hashsalt": "riverside-monitoring", "svg.fonttype": "none"}
    ):
        for name, figure in {
            "xbar-range": xr_figure,
            "handoff-proportion": p_figure,
        }.items():
            svg = BytesIO()
            figure.savefig(svg, format="svg", metadata={"Date": None})
            files[f"{name}.svg"] = svg.getvalue()
    evidence = {
        "source": "Constructed synthetic teaching inputs",
        "signal_rule": "Value strictly outside the applicable limits",
        "lookup": {
            "phase_i_point_ids": lookup_baseline_ids,
            "unit": "seconds",
            "subgroup": "Five comparable lookups, one per coordinator in the session",
            "missing": "Fewer than five recorded lookups leaves a gap on both panels",
            "constants": xbar_r_constants,
            "reference": "https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc321.htm",
        },
        "handoff": {
            "phase_i_point_ids": proportion_baseline_ids,
            "outcome": "First clinical review recorded within two calendar days after "
            "administrative completion, using a synthetic teaching threshold",
            "denominator": "Mature, evaluable referrals",
            "center": "Total Phase I on-time cases divided by total Phase I evaluable cases",
            "limits": "Point-specific three-sigma binomial approximation, clipped to [0, 1]",
            "missing": "Zero evaluable cases leaves a gap and unavailable point-specific limits",
            "reference": "https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc332.htm",
        },
        "software_versions": {
            "python": python_version(),
            **{
                package: version(package)
                for package in ("marimo", "matplotlib", "polars")
            },
        },
        "artifact_sha256": {
            name: hashlib.sha256(data).hexdigest() for name, data in files.items()
        },
    }
    files["evidence.json"] = json.dumps(evidence, indent=2, allow_nan=False).encode(
        "utf-8"
    )
    bundle = BytesIO()
    with ZipFile(bundle, "w") as archive:
        for name, data in files.items():
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
    evidence_zip = bundle.getvalue()
    mo.download(
        evidence_zip,
        filename="riverside-monitoring-evidence.zip",
        label="Download chart inputs, limits, and SVGs",
    )
    return (evidence_zip,)


if __name__ == "__main__":
    app.run()
