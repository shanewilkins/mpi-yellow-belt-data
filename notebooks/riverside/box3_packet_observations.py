"""Work the observed timing and first-inspection defect measures for Box 3."""

import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    import hashlib
    import json
    from importlib.metadata import version
    from io import BytesIO
    from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

    import lss4py as lss
    import marimo as mo
    import polars as pl

    from mpi_yellow_belt_data.resources import asset_file

    return (
        BytesIO,
        ZIP_DEFLATED,
        ZipFile,
        ZipInfo,
        asset_file,
        hashlib,
        json,
        lss,
        mo,
        pl,
        version,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    # Box 3 · Packet timing and first-inspection defects

    The January 12 practice observations cover eight packets through noon.
    These records are separate from the December Riverside referral extract.
    Work out the timing of OBS-01 from its source rows, then compare it with
    OBS-03. For defects, count the applicable field checks and the packets
    separately. Which denominator answers each question?
    """)
    return


@app.cell
def _(asset_file, pl):
    source_files = {
        name: asset_file("docs/riverside/intake_packet/" + name).read_bytes()
        for name in ("packets.csv", "task_observations.csv", "defect_checks.csv")
    }
    packets = pl.read_csv(source_files["packets.csv"]).with_columns(
        pl.col(
            "opened_local", "completed_local", "observed_through_local"
        ).str.to_datetime("%Y-%m-%d %H:%M")
    )
    tasks = pl.read_csv(source_files["task_observations.csv"]).with_columns(
        pl.col("start_local", "end_local").str.to_datetime("%Y-%m-%d %H:%M")
    )
    checks = pl.read_csv(source_files["defect_checks.csv"])
    return checks, packets, source_files, tasks


@app.cell
def _(lss, packets, pl, tasks):
    if packets["packet_id"].is_duplicated().any():
        raise ValueError("Each practice packet must have one boundary record.")
    inventory = packets.with_columns(
        timing_status=pl.when(pl.col("completed_local").is_null())
        .then(pl.lit("Unresolved at cutoff"))
        .when(pl.col("packet_id").is_in(tasks["packet_id"].implode()))
        .then(pl.lit("Timed task record available"))
        .otherwise(pl.lit("No timed task record")),
        inspection_status=pl.when(pl.col("completed_local").is_null())
        .then(pl.lit("Unresolved at cutoff"))
        .when(pl.col("route") != "standard")
        .then(pl.lit("Additional-verification route"))
        .otherwise(pl.lit("Completed standard route")),
    )
    observed_tasks = (
        tasks.join(packets, on="packet_id", how="left", validate="m:1")
        .sort("packet_id", "start_local", "observation_id")
        .with_columns(
            task_minutes=(
                pl.col("end_local") - pl.col("start_local")
            ).dt.total_minutes(),
            prior_end=pl.col("end_local").shift().over("packet_id"),
        )
    )
    if (
        observed_tasks["observation_id"].is_duplicated().any()
        or observed_tasks.filter(
            pl.any_horizontal(
                pl.col(
                    "start_local",
                    "end_local",
                    "opened_local",
                    "completed_local",
                    "observed_through_local",
                ).is_null(),
                pl.col("task_minutes") <= 0,
                pl.col("start_local") < pl.col("opened_local"),
                pl.col("end_local") > pl.col("completed_local"),
                pl.col("completed_local") > pl.col("observed_through_local"),
                pl.col("start_local") < pl.col("prior_end"),
                ~pl.col("value_add_under_convention").is_in([0, 1]).fill_null(False),
            )
        ).height
    ):
        raise ValueError(
            "Timed tasks need unique IDs and valid, nonoverlapping intervals inside completed packet boundaries."
        )
    task_minutes = observed_tasks.select(*tasks.columns, "task_minutes")
    timing = (
        observed_tasks.group_by("packet_id", "opened_local", "completed_local")
        .agg(
            pl.col("task_minutes").sum().alias("touch_minutes"),
            pl.col("task_minutes")
            .filter(pl.col("value_add_under_convention") == 1)
            .sum()
            .alias("value_add_minutes"),
        )
        .with_columns(
            elapsed_minutes=(
                pl.col("completed_local") - pl.col("opened_local")
            ).dt.total_minutes()
        )
        .with_columns(
            outside_recorded_tasks_minutes=pl.col("elapsed_minutes")
            - pl.col("touch_minutes")
        )
        .sort("packet_id")
    )
    pce_inputs = {
        "lead_time_column": "elapsed_minutes",
        "value_add_time_column": "value_add_minutes",
    }
    pce_by_packet = lss.process_cycle_efficiency(
        timing, **pce_inputs, key_column="packet_id"
    )
    pce_pooled = lss.process_cycle_efficiency(
        timing,
        **pce_inputs,
        aggregation="cohort",
        case_id_column="packet_id",
        unit="minutes",
        clock="Local clock on January 12, 2026",
        boundary="Packet open to recorded administrative completion",
        cohort="January practice packets with timed task records",
        value_add_convention="Successful review that establishes a usable packet",
    )
    timing_results = timing.join(
        pce_by_packet.to_frame().select(
            pl.col("key").alias("packet_id"), pl.col("value").alias("pce_percent")
        ),
        on="packet_id",
        validate="1:1",
        maintain_order="left",
    )
    return inventory, pce_by_packet, pce_pooled, task_minutes, timing_results


@app.cell
def _(checks, inventory, lss, pl):
    opportunity_names = ["required_attachment", "referral_reason", "contact_field"]
    inspected = inventory.filter(
        pl.col("inspection_status") == "Completed standard route"
    )
    expected_grid = inspected.select("packet_id").join(
        pl.DataFrame({"opportunity": opportunity_names}), how="cross"
    )
    check_keys = ["packet_id", "opportunity"]
    if (
        checks.select(check_keys).is_duplicated().any()
        or not checks["defect"].is_in([0, 1]).fill_null(False).all()
        or expected_grid.join(checks, on=check_keys, how="anti").height
        or checks.join(expected_grid, on=check_keys, how="anti").height
    ):
        raise ValueError(
            "Supply one binary defect check per applicable field per completed standard-route packet."
        )
    inspection_counts = (
        checks.group_by("packet_id")
        .agg(pl.len().alias("opportunities"), pl.col("defect").sum().alias("defects"))
        .sort("packet_id")
    )
    defect_result = lss.process_yield(
        inspection_counts.select(pl.col("defects").sum()),
        opportunities=checks.height,
        units=inspected.height,
    )
    return defect_result, inspection_counts


@app.cell
def _(
    checks,
    defect_result,
    inspection_counts,
    inventory,
    mo,
    pce_pooled,
    task_minutes,
    timing_results,
):
    mo.vstack(
        [
            mo.md("""
        ## Elapsed time, touch time, and PCE

        Elapsed time runs from packet open to administrative completion.
        Touch time sums the recorded active task intervals across both actors.
        The balance is time outside the recorded tasks. The timing sheet alone
        cannot determine what happened in that time. Packets without timed
        tasks remain in the inventory.

        Under the classroom convention, only the successful review that
        establishes a usable packet counts as value-adding. Divide those
        minutes by elapsed minutes. Which task rows determine the numerator?
        """),
            mo.ui.table(timing_results, selection=None),
            mo.md(
                f"Pooling the timed packets gives **{pce_pooled.values[0]:.1f}%** "
                "PCE. Divide total value-adding minutes by total elapsed minutes "
                "to give each elapsed minute equal weight."
            ),
            mo.md("""
        ## Defects at first intake inspection

        Count one packet as one unit. Each completed standard-route packet
        has three applicable field checks. Count one defect for each failed
        check, including when multiple checks fail on the same packet.
        """),
            mo.ui.table(inspection_counts, selection=None),
            mo.md(
                f"**{defect_result.defect_count} defects** across "
                f"**{defect_result.units} packets** and **{defect_result.opportunities} checks** "
                f"give **{defect_result.defects_per_unit:.3f} defects per unit** "
                f"and **{defect_result.dpmo:,.0f} defects per million opportunities**. "
                "How many distinct packets had at least one defect?"
            ),
            mo.accordion(
                {
                    "Inspect all eight packets and their inclusion status": mo.ui.table(
                        inventory, selection=None
                    ),
                    "Inspect timed tasks and observation IDs": mo.ui.table(
                        task_minutes, selection=None
                    ),
                    "Inspect the first-inspection field checks": mo.ui.table(
                        checks, selection=None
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
    defect_result,
    hashlib,
    inspection_counts,
    inventory,
    json,
    mo,
    pce_by_packet,
    pce_pooled,
    source_files,
    task_minutes,
    timing_results,
    version,
):
    files = {f"inputs/{name}": contents for name, contents in source_files.items()}
    files.update(
        {
            f"{name}.csv": table.write_csv().encode()
            for name, table in {
                "packet-inventory": inventory,
                "task-minutes": task_minutes,
                "packet-timing": timing_results,
                "inspection-counts": inspection_counts,
            }.items()
        }
    )
    files["results.json"] = json.dumps(
        {
            "pce_by_packet": pce_by_packet.to_dict(),
            "pooled_pce": pce_pooled.to_dict(),
            "defects": defect_result.to_dict(),
        },
        indent=2,
        allow_nan=False,
    ).encode()
    files["evidence.json"] = json.dumps(
        {
            "fixture": "Riverside intake packet, January 12, 2026 practice observations through noon",
            "minutes": "Local clock, packet open to recorded administrative completion",
            "value_add": "Successful review that establishes a usable packet",
            "inspection": "First intake field checks on completed standard-route packets",
            "software_versions": {
                name: version(name) for name in ("lss4py", "marimo", "polars")
            },
            "artifact_sha256": {
                name: hashlib.sha256(contents).hexdigest()
                for name, contents in files.items()
            },
        },
        indent=2,
    ).encode()
    bundle = BytesIO()
    with ZipFile(bundle, "w") as archive:
        for filename, data in files.items():
            archive.writestr(ZipInfo(filename), data, compress_type=ZIP_DEFLATED)
    evidence_zip = bundle.getvalue()
    mo.download(
        evidence_zip,
        filename="riverside-box3-packet-observations.zip",
        label="Download practice inputs, timing and first-inspection evidence",
    )
    return (evidence_zip,)


if __name__ == "__main__":
    app.run()
