"""Select recorded administrative completion for prepared Riverside cohorts."""

from datetime import date

import polars as pl


def select_observations(
    referrals: pl.LazyFrame, events: pl.LazyFrame, cutoff: date
) -> pl.DataFrame:
    """Select the earliest visible completion without changing the referral unit."""
    visible = (
        events.filter(
            pl.col("event_type") == "admin_complete",
            pl.col("recorded_date") <= cutoff,
        )
        .select("referral_id", "event_id", "occurred_date", "recorded_date")
        .join(referrals.select("referral_id"), on="referral_id", how="semi")
        .unique()
        .collect()
    )
    if visible["event_id"].null_count() or visible["event_id"].is_duplicated().any():
        raise ValueError("Visible completion records require distinct event IDs")
    if visible.filter(
        pl.col("occurred_date").is_null()
        | (pl.col("occurred_date") > pl.col("recorded_date"))
    ).height:
        raise ValueError("Visible completion has an invalid occurrence date")
    first = (
        visible.sort("occurred_date", "recorded_date", "event_id")
        .unique(subset="referral_id", keep="first", maintain_order=True)
        .lazy()
    )
    observations = (
        referrals.select("referral_id", "order_date")
        .join(first, on="referral_id", how="left", validate="1:1")
        .with_columns(
            (pl.col("occurred_date") - pl.col("order_date"))
            .dt.total_days()
            .alias("elapsed_days")
        )
        .sort("referral_id")
        .collect()
    )
    if (
        observations["order_date"].null_count()
        or observations.filter(pl.col("elapsed_days") < 0).height
    ):
        raise ValueError(
            "Order dates are required and must precede or equal completion"
        )
    return observations
