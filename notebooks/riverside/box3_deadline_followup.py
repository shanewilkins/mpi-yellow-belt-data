"""Riverside Box 3 companion for recorded-by-deadline follow-up."""

import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import polars as pl
    from mpi_yellow_belt_data.resources import asset_file

    import lss4py

    return asset_file, lss4py, mo, pl


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    # Box 3 · Recorded-by-deadline follow-up

    These six synthetic referrals let you hand-check the deadline measure.
    The promised outcome is administrative completion **recorded** by the due
    date. Each due date is supplied. Evaluate what was visible at the end of
    January 12, 2026, using continuous record coverage through each stated
    coverage date.

    Before running the calculation, identify which cases belong in the
    headline denominator and explain the two dates on the late record.
    """)
    return


@app.cell
def _(asset_file, lss4py, mo, pl):
    calculate_followup = getattr(lss4py, "deadline_followup", None)
    mo.stop(
        calculate_followup is None,
        mo.md(
            "This companion requires an installed lss4py wheel with deadline_followup."
        ),
    )
    assert calculate_followup is not None
    source = asset_file("docs/riverside/intake_packet/deadline-followup.csv")
    observations = pl.read_csv(source, try_parse_dates=True)
    followup = calculate_followup(
        observations,
        as_of="2026-01-12",
        boundary="Referral order to first administrative completion recorded",
        cohort="Six synthetic Riverside hand checks",
    )
    return (followup,)


@app.cell
def _(followup, mo, pl):
    case_table = pl.DataFrame(followup.cases)
    rate = "unavailable" if followup.miss_rate is None else f"{followup.miss_rate:.1%}"
    totals = followup.status_counts
    mo.vstack(
        [
            mo.md(
                f"**{followup.miss_count} misses out of {followup.evaluable_count} "
                f"mature, evaluable referrals ({rate}).** "
                f"All {len(followup.cases)} referrals are visible below. "
                f"The inventory includes {totals['pending']} pending and "
                f"{totals['insufficient_evidence']} with insufficient evidence."
            ),
            mo.ui.table(case_table, selection=None),
            mo.md(
                "Check the early on-time referral. Its outcome is established, "
                "and its due date keeps it outside the mature denominator. "
                "Explain why the absence of a completion record supports a miss "
                "for one case and leaves the other case unresolved."
            ),
            mo.download(
                data=followup.to_json(),
                filename="box3-deadline-followup.json",
                label="Download Box 3 deadline evidence",
            ),
        ]
    )
    return


if __name__ == "__main__":
    app.run()
