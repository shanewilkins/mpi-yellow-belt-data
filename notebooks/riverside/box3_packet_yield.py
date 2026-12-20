"""Riverside Box 3 companion for the January packet-check observations."""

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
    # Box 3 · Packet-check yield by route

    Use the January packet exercise to answer two questions. How often did a
    completed packet pass each required stage on the first attempt? How many
    completed packets passed every stage on the first attempt?

    The January observations are a separate teaching fixture from the December
    referral extract. Keep the practice packet IDs and attempt IDs with any
    summary you carry into Box 3.
    """)
    return


@app.cell
def _(asset_file, lss4py, mo, pl):
    calculate_route_yield = getattr(lss4py, "route_yield", None)
    mo.stop(
        calculate_route_yield is None,
        mo.md("This companion requires an installed lss4py wheel with `route_yield`."),
    )
    assert calculate_route_yield is not None
    packet_dir = "docs/riverside/intake_packet/"
    packets = pl.read_csv(asset_file(packet_dir + "packets.csv")).with_columns(
        pl.col("completed_local").is_not_null().alias("completed")
    )
    attempts = pl.read_csv(asset_file(packet_dir + "packet_attempts.csv"))
    route_result = calculate_route_yield(
        packets,
        attempts,
        route_stages={
            "standard": ["packet_check", "completion_verify"],
            "additional_verification": [
                "packet_check",
                "additional_verify",
                "completion_verify",
            ],
        },
        cohort="January 12 practice packets observed through noon",
    )
    return (route_result,)


@app.cell
def _(mo, pl, route_result):
    stage_table = pl.DataFrame(
        [
            {"route": route, **stage}
            for route, summary in route_result.routes.items()
            for stage in summary["stages"]
        ]
    )
    standard = route_result.routes["standard"]
    unresolved = standard["unresolved_packet_ids"]
    first_pass = standard["end_to_end_first_pass_packet_ids"]
    mo.vstack(
        [
            mo.md(
                f"The inventory contains **{len(route_result.packets)} packets**. "
                f"The standard route has **{len(standard['completed_packet_ids'])} completed** "
                f"packets and unresolved packet **{', '.join(unresolved)}**."
            ),
            mo.ui.table(stage_table, selection=None),
            mo.md(
                f"The standard-route stage product is "
                f"**{standard['rolled_throughput_yield']:.1%}**. "
                f"Observed end-to-end first pass is "
                f"**{standard['observed_end_to_end_first_pass']:.1%}**, "
                f"from {', '.join(first_pass)}. "
                "Which packets returned at each stage? Check the attempt histories below."
            ),
            mo.accordion(
                {"Packet and attempt evidence": mo.json(route_result.packets)}
            ),
            mo.download(
                data=route_result.to_json(),
                filename="box3-packet-yield.json",
                label="Download Box 3 packet evidence",
            ),
        ]
    )
    return


if __name__ == "__main__":
    app.run()
