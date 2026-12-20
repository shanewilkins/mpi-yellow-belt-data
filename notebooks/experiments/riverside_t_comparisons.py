"""Compare Riverside lookup times in three constructed teaching studies."""

import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    import json
    from importlib.metadata import version
    from math import sqrt
    from platform import python_version

    import lss4py as lss
    import marimo as mo
    import numpy as np
    import polars as pl
    from scipy import stats

    return json, lss, mo, np, pl, python_version, sqrt, stats, version


@app.cell
def _(mo):
    benchmark = 120
    worthwhile_savings = 20
    confidence = 0.95
    protocol = {
        "source": "Constructed synthetic teaching records for Riverside",
        "outcome": "Seconds from opening the practice packet to identifying its correct next owner",
        "analysis_unit": "One coordinator, or one difference per coordinator in the paired study",
        "benchmark_seconds": benchmark,
        "worthwhile_savings_seconds": worthwhile_savings,
        "confidence_level": confidence,
        "alternative": "two-sided",
        "one_sample": "One lookup on the current view per coordinator",
        "paired": "Each coordinator uses both views with different equivalent packets; "
        "view and packet order are counterbalanced",
        "independent": "Separate coordinator groups use one view each on the same practice packet; "
        "randomize view assignment in a real replication",
        "target": "Mean lookup time or mean savings for comparable coordinators on these practice tasks",
        "quality_rule": "Report correct, incorrect and unfinished outcomes. Pause the worked "
        "timing comparison for review if any outcome is incomplete or incorrect.",
    }
    mo.md(f"""
    # Riverside · Comparing lookup times

    A coordinator opens a referral packet and identifies who owns the next action.
    Riverside wants to know whether a clearer checklist helps. The three exercises
    use **constructed synthetic records** from a practice setting.

    **Outcome.** {protocol["outcome"]}. Report correctness and completion alongside
    time. An incorrect answer or unfinished lookup sends the comparison for review.

    **Decisions for the exercise.** The current-view benchmark is **{benchmark} seconds**.
    A checklist saving of **{worthwhile_savings} seconds** per lookup would matter for
    this lesson. Use **95% two-sided intervals**, and compare the estimate and its
    uncertainty with the appropriate target.
    """)
    return benchmark, confidence, protocol, worthwhile_savings


@app.cell
def _(pl):
    one_sample = pl.DataFrame(
        [
            {
                "coordinator_id": f"O-{i:02d}",
                "view": "current",
                "packet": "O-A",
                "seconds": seconds,
                "outcome": "correct",
            }
            for i, seconds in enumerate(
                [101, 125, 137, 112, 118, 132, 109, 123, 128, 116], 1
            )
        ]
    )
    # Constructed times and differences define a practice scenario before analysis.
    current_times = (105, 118, 112, 130, 98, 121, 113, 117, 129, 106, 119, 108)
    savings = (18, 25, 12, 34, 9, 29, 14, 23, 32, 17, 26, 10)
    pair_records = []
    for position, (current_seconds, saving) in enumerate(
        zip(current_times, savings, strict=True)
    ):
        views = (
            ("current", "checklist") if position % 2 == 0 else ("checklist", "current")
        )
        packets = ("P-A", "P-B") if position % 4 < 2 else ("P-B", "P-A")
        for period, (view, packet) in enumerate(zip(views, packets, strict=True), 1):
            pair_records.append(
                {
                    "match_id": f"P-{position + 1:02d}",
                    "period": period,
                    "view": view,
                    "packet": packet,
                    "seconds": current_seconds
                    if view == "current"
                    else current_seconds - saving,
                    "outcome": "correct",
                }
            )
    paired_lookup = pl.DataFrame(pair_records)
    independent_lookup = pl.DataFrame(
        [
            {
                "coordinator_id": f"I-{view}-{number:02d}",
                "view": view,
                "packet": "I-A",
                "seconds": seconds,
                "outcome": "correct",
            }
            for view, group in (
                ("current", (98, 122, 144, 101, 119, 136, 127, 109, 156, 115)),
                ("checklist", (80, 107, 93, 103, 99, 88, 117, 91)),
            )
            for number, seconds in enumerate(group, 1)
        ]
    )
    return independent_lookup, one_sample, paired_lookup


@app.cell
def _(np, pl):
    def finite_variable(values, label):
        numbers = np.asarray(values, dtype=float)
        if len(numbers) < 2 or not np.all(np.isfinite(numbers)) or np.ptp(numbers) == 0:
            raise ValueError(f"{label} needs at least two finite, varying values.")
        return numbers

    def check_outcomes(rows):
        if rows.filter(pl.col("outcome").fill_null("unfinished") != "correct").height:
            raise ValueError(
                "Review incorrect or unfinished lookups before comparing their times."
            )
        elapsed = np.asarray(rows["seconds"].to_list(), dtype=float)
        if not np.all(np.isfinite(elapsed)) or np.any(elapsed <= 0):
            raise ValueError(
                "Each correct lookup requires a positive, finite time in seconds."
            )

    def match_pairs(rows):
        check_outcomes(rows)
        invalid = (
            rows.filter(
                pl.col("match_id").fill_null("").str.strip_chars().eq("")
                | ~pl.col("view").fill_null("").is_in(["current", "checklist"])
            ).height
            or rows.select("match_id", "view").is_duplicated().any()
        )
        if invalid:
            raise ValueError("Each match ID needs one row per declared view.")
        if rows.is_empty():
            raise ValueError("Provide the two lookup records for each coordinator.")
        pairs = rows.pivot(on="view", index="match_id", values="seconds").sort(
            "match_id"
        )
        if (
            set(pairs.columns) != {"match_id", "current", "checklist"}
            or pairs.drop("match_id").null_count().sum_horizontal().item() != 0
        ):
            raise ValueError("Each matched coordinator needs both lookup times.")
        return pairs.with_columns(
            savings_seconds=pl.col("current") - pl.col("checklist")
        )

    return check_outcomes, finite_variable, match_pairs


@app.cell
def _(
    benchmark,
    check_outcomes,
    confidence,
    finite_variable,
    independent_lookup,
    lss,
    match_pairs,
    mo,
    np,
    one_sample,
    paired_lookup,
    pl,
    stats,
):
    check_outcomes(one_sample)
    current = finite_variable(one_sample["seconds"], "The single sample")
    mean_interval = lss.mean_confidence_interval(
        one_sample,
        column="seconds",
        unit="seconds",
        confidence_level=confidence,
        missing="raise",
        cohort="One current-view lookup per coordinator",
    )
    sample_test = stats.ttest_1samp(current, popmean=benchmark, alternative="two-sided")
    sample_low, sample_high = mean_interval.confidence_interval

    pairs = match_pairs(paired_lookup)
    differences = finite_variable(pairs["savings_seconds"], "The paired differences")
    paired_test = stats.ttest_rel(
        pairs["current"], pairs["checklist"], alternative="two-sided"
    )
    paired_interval = paired_test.confidence_interval(confidence_level=confidence)

    check_outcomes(independent_lookup)
    mo.stop(
        independent_lookup["coordinator_id"].is_duplicated().any(),
        mo.md(
            "The independent example needs one observation per coordinator across both groups."
        ),
    )
    independent_current = finite_variable(
        independent_lookup.filter(pl.col("view") == "current")["seconds"],
        "Current-view group",
    )
    independent_checklist = finite_variable(
        independent_lookup.filter(pl.col("view") == "checklist")["seconds"],
        "Checklist group",
    )
    welch = stats.ttest_ind(
        independent_current,
        independent_checklist,
        equal_var=False,
        alternative="two-sided",
    )
    welch_interval = welch.confidence_interval(confidence_level=confidence)

    results = [
        {
            "design": "Paired",
            "effect": "Current − checklist",
            "n_current": pairs.height,
            "n_checklist": pairs.height,
            "effect_seconds": float(np.mean(differences)),
            "ci_low_seconds": float(paired_interval.low),
            "ci_high_seconds": float(paired_interval.high),
            "t": float(paired_test.statistic),
            "df": float(paired_test.df),
            "p_value": float(paired_test.pvalue),
        },
        {
            "design": "One sample",
            "effect": "Current − benchmark",
            "n_current": len(current),
            "n_checklist": None,
            "effect_seconds": float(np.mean(current) - benchmark),
            "ci_low_seconds": float(sample_low - benchmark),
            "ci_high_seconds": float(sample_high - benchmark),
            "t": float(sample_test.statistic),
            "df": float(sample_test.df),
            "p_value": float(sample_test.pvalue),
        },
        {
            "design": "Independent (Welch)",
            "effect": "Current − checklist",
            "n_current": len(independent_current),
            "n_checklist": len(independent_checklist),
            "effect_seconds": float(
                np.mean(independent_current) - np.mean(independent_checklist)
            ),
            "ci_low_seconds": float(welch_interval.low),
            "ci_high_seconds": float(welch_interval.high),
            "t": float(welch.statistic),
            "df": float(welch.df),
            "p_value": float(welch.pvalue),
        },
    ]
    return mean_interval, pairs, results


@app.cell
def _(independent_lookup, mo, one_sample, paired_lookup, pl):
    quality = [
        {
            "design": design,
            "correct": rows.filter(pl.col("outcome") == "correct").height,
            "incorrect": rows.filter(pl.col("outcome") == "incorrect").height,
            "unfinished": rows.filter(pl.col("outcome") == "unfinished").height,
            "excluded": 0,
        }
        for design, rows in (
            ("Paired", paired_lookup),
            ("One sample", one_sample),
            ("Independent (Welch)", independent_lookup),
        )
    ]
    mo.vstack(
        [
            mo.md("### Lookup quality and exclusions"),
            mo.ui.table(quality, selection=None),
        ]
    )
    return (quality,)


@app.cell
def _(
    benchmark,
    independent_lookup,
    mean_interval,
    mo,
    one_sample,
    paired_lookup,
    pairs,
    results,
    worthwhile_savings,
):
    paired_result = results[0]
    mo.vstack(
        [
            mo.md(f"""
            ## Worked example · Same coordinators, two views

            Match the records by coordinator ID and subtract checklist time
            from current-view time. Positive differences mean seconds saved.
            Each coordinator contributes one difference. The two packet
            versions and the view order vary across coordinators.

            Estimated savings are **{float(paired_result["effect_seconds"]):.1f} seconds**
            with a 95% interval of **{float(paired_result["ci_low_seconds"]):.1f} to
            {float(paired_result["ci_high_seconds"]):.1f} seconds**. The interval
            supports some saving and straddles the **{worthwhile_savings}-second**
            target, leaving practical importance unresolved.
            """),
            mo.ui.table(pairs, selection=None),
            mo.md(f"""
            ## Compare the designs

            The one-sample estimate for the current-view mean is
            **{mean_interval.mean:.1f} seconds**, with a 95% interval of
            **{mean_interval.confidence_interval[0]:.1f} to
            {mean_interval.confidence_interval[1]:.1f} seconds**. The test compares
            that mean with the {benchmark}-second benchmark.

            The independent example compares separate coordinator groups using
            Welch's method, which allows different group variances. Read each
            comparison's direction, estimate, interval and p-value together.
            """),
            mo.ui.table(results, selection=None),
            mo.accordion(
                {
                    "Paired source records": mo.ui.table(paired_lookup, selection=None),
                    "One-sample source records": mo.ui.table(
                        one_sample, selection=None
                    ),
                    "Independent source records": mo.ui.table(
                        independent_lookup, selection=None
                    ),
                }
            ),
        ]
    )
    return


@app.cell
def _(mo):
    sample_size = mo.ui.slider(
        6, 60, step=3, value=12, label="Number of matched coordinators"
    )
    mo.vstack([mo.md("## Precision and transfer"), sample_size])
    return (sample_size,)


@app.cell
def _(mo, sample_size, sqrt, stats):
    assumed_sd = 12.0
    n = int(sample_size.value)
    half_width = float(stats.t.ppf(0.975, n - 1) * assumed_sd / sqrt(n))
    precision = {
        "n": n,
        "assumed_sd_seconds": assumed_sd,
        "half_width_seconds": half_width,
    }
    mo.md(f"""
    Hold the standard deviation of the paired differences at **12 seconds**.
    At **{n} matched coordinators**, the illustrative 95% half-width is
    **{half_width:.2f} seconds**. Change the sample size and explain what happens
    to the half-width while variability stays fixed.

    Check the design before using a t procedure. Identify the analysis unit,
    whether records are independent across units, whether the pairing is real,
    and whether extreme observations or skew need review. The operational
    Riverside pilot uses different periods and selected sites. Explain which
    parts of the lookup finding could transfer and what you would need to
    verify in live work.
    """)
    return (precision,)


@app.cell
def _(
    independent_lookup,
    json,
    mean_interval,
    mo,
    one_sample,
    paired_lookup,
    pairs,
    precision,
    protocol,
    python_version,
    quality,
    results,
    version,
):
    evidence = {
        "protocol": protocol,
        "records": {
            "one_sample": one_sample.to_dicts(),
            "paired": paired_lookup.to_dicts(),
            "independent": independent_lookup.to_dicts(),
        },
        "paired_differences": pairs.to_dicts(),
        "lookup_quality": quality,
        "one_sample_mean_interval": mean_interval.to_dict(),
        "comparisons": results,
        "precision_example": precision,
        "software_versions": {
            "python": python_version(),
            **{
                name: version(name)
                for name in ("lss4py", "numpy", "polars", "scipy", "marimo")
            },
        },
    }
    mo.download(
        json.dumps(evidence, indent=2, allow_nan=False),
        filename="riverside-t-comparisons-evidence.json",
        label="Download study records and results",
    )
    return (evidence,)


if __name__ == "__main__":
    app.run()
