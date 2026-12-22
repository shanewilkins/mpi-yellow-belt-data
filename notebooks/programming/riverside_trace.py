import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _():
    import csv
    import io
    import sys
    from datetime import date

    import marimo as mo

    return csv, date, io, mo, sys


@app.cell(hide_code=True)
def _(csv, io):
    # BEGIN COURSE EXCERPT
    archive_sha256 = "e6118342d47f639e0a89b454bfd1a7d4f8bbdcbe46907a53d7e67c2215f8a08c"
    referrals_csv = """referral_id,patient_id,order_date,source_site,source_type,specialty,priority,travel_minutes,inherited,record_available_date
RV2-0000011,PT0065292,2024-10-03,AP08,affiliated_primary_care,neurology,urgent,157,1,2025-01-01
RV2-0002006,PT0105544,2025-01-01,IP12,independent_practice,neurology,routine,20,0,2025-01-01
RV2-0002018,PT0027747,2025-01-01,IP15,independent_practice,neurology,routine,66,0,2025-01-01
RV2-0002153,PT0002556,2025-01-01,IP12,independent_practice,neurology,routine,79,0,2025-01-01
"""
    events_csv = """event_id,referral_id,occurred_date,recorded_date,event_type,owner,detail
EV00000065,RV2-0000011,2025-01-01,2025-01-01,order_received,local_referral_staff,inherited_open_record
EV00000067,RV2-0000011,2025-01-06,2025-01-07,contact_attempt,local_referral_staff,reached
EV00000068,RV2-0000011,2025-01-10,2025-01-10,clinical_review,specialty,review_started
EV00000069,RV2-0000011,2025-01-10,2025-01-12,clinical_ready,specialty,
EV00000070,RV2-0000011,2025-01-03,2025-01-06,authorization_requested,authorization_team,
EV00013210,RV2-0002006,2025-01-01,2025-01-01,order_received,local_referral_staff,new_episode
EV00013211,RV2-0002006,2025-01-03,2025-01-05,admin_complete,local_referral_staff,
EV00013213,RV2-0002006,2025-01-06,2025-01-07,clinical_review,specialty,review_started
EV00013214,RV2-0002006,2025-01-06,2025-01-09,clinical_ready,specialty,
EV00013215,RV2-0002006,2025-01-03,2025-01-06,authorization_requested,authorization_team,
EV00013216,RV2-0002006,2025-01-14,2025-01-16,authorization_received,authorization_team,
EV00013287,RV2-0002018,2025-01-01,2025-01-01,order_received,local_referral_staff,new_episode
EV00013288,RV2-0002018,2025-01-06,2025-01-08,admin_complete,local_referral_staff,
EV00013289,RV2-0002018,2025-01-01,2025-01-02,contact_attempt,local_referral_staff,reached
EV00013290,RV2-0002018,2025-01-13,2025-01-13,clinical_review,specialty,review_started
EV00013292,RV2-0002018,2025-01-20,2025-01-23,clinical_response_received,referring_practice,
EV00013293,RV2-0002018,2025-01-20,2025-01-23,clinical_ready,specialty,
EV00014156,RV2-0002153,2025-01-01,2025-01-01,order_received,local_referral_staff,new_episode
EV00014157,RV2-0002153,2025-01-01,2025-01-01,documents_requested,local_referral_staff,administrative_check
EV00014159,RV2-0002153,2025-01-09,2025-01-11,admin_complete,local_referral_staff,
EV00014160,RV2-0002153,2025-01-06,2025-01-07,contact_attempt,local_referral_staff,reached
EV00014161,RV2-0002153,2025-01-13,2025-01-14,clinical_review,specialty,review_started
EV00014162,RV2-0002153,2025-01-13,2025-01-15,clinical_clarification_requested,specialty,clinical_question_or_workup
EV01002092,RV2-0000011,2025-01-10,2025-01-10,reminder_sent,specialty,
EV01002093,RV2-0000011,2025-01-13,2025-01-14,internal_visit,specialty,
EV01008986,RV2-0002153,2025-01-17,2025-01-18,booking_requested,specialty,
EV01008987,RV2-0002153,2025-01-17,2025-01-17,appointment_booked,specialty,2025-01-28
EV01008988,RV2-0002153,2025-01-27,2025-01-27,reminder_sent,specialty,
EV01008989,RV2-0002153,2025-01-28,2025-01-29,internal_visit,specialty,
"""
    # END COURSE EXCERPT
    referrals = list(csv.DictReader(io.StringIO(referrals_csv)))
    events = list(csv.DictReader(io.StringIO(events_csv)))
    return archive_sha256, events, referrals


@app.cell(hide_code=True)
def _(archive_sha256, events, mo, referrals, sys):
    _runtime = "browser" if sys.platform == "emscripten" else "external Python process"
    mo.md(f"""
    # Where did the eight days come from?
    Riverside 2.0.0 · Initial extract through December 31, 2025

    {len(referrals)} selected referrals · {len(events)} events · {_runtime} · marimo {mo.__version__}

    Initial archive SHA-256 · `{archive_sha256}`

    ### 1. Check the records
    Start with RV2-0002006. Find its order date and the earliest **admin_complete**
    occurrence. Write down the event ID and interval. Repeat for RV2-0002153
    before revealing the calculation. Both waits are in calendar days.
    """)
    return


@app.cell(hide_code=True)
def _(mo, referrals):
    picker = mo.ui.dropdown(
        sorted(row["referral_id"] for row in referrals),
        value="RV2-0002006",
        label="Referral",
    )
    picker  # noqa: B018
    return (picker,)


@app.cell(hide_code=True)
def _(picker):
    selected_referral = picker.value
    return (selected_referral,)


@app.cell(hide_code=True)
def _(events, mo, referrals, selected_referral):
    (episode,) = [r for r in referrals if r["referral_id"] == selected_referral]
    history = sorted(
        [r for r in events if r["referral_id"] == selected_referral],
        key=lambda r: (r["occurred_date"], r["event_id"]),
    )
    mo.vstack(
        [
            mo.md("### Referral record"),
            mo.ui.table([episode], selection=None),
            mo.md("### Recorded events"),
            mo.ui.table(history, selection=None, pagination=False),
        ]
    )
    return episode, history


@app.cell(hide_code=True)
def _(date, episode, history, mo):
    order_day = date.fromisoformat(episode["order_date"])
    first_completion_day = None
    completion_id = None
    for _event in history:
        if _event["event_type"] == "admin_complete":
            first_completion_day = date.fromisoformat(_event["occurred_date"])
            completion_id = _event["event_id"]
            break
    days_to_admin = (
        None
        if first_completion_day is None
        else (first_completion_day - order_day).days
    )
    _points = [(order_day, "Order", episode["referral_id"])] + [
        (date.fromisoformat(r["occurred_date"]), r["event_type"], r["event_id"])
        for r in history
    ]
    _span = max(1, (_points[-1][0] - order_day).days)
    _rows = []
    for _day, _label, _key in _points:
        _left = 100 * (_day - order_day).days / _span
        _rows.append(
            mo.hstack(
                [
                    mo.md(f"**{_day}** · `{_key}`  \n`{_label}`"),
                    mo.Html(
                        f'<div style="border-bottom:1px solid #999;margin:0 10px"><span style="position:relative;left:{_left}%;color:#16857c">●</span></div>'
                    ),
                ],
                widths=[3, 2],
            )
        )
    mo.vstack([mo.md("### Order and events by occurrence date"), *_rows])
    return completion_id, days_to_admin, first_completion_day, order_day


@app.cell(hide_code=True)
def _(mo):
    reveal = mo.ui.checkbox(label="Check my interval")
    reveal  # noqa: B018
    return (reveal,)


@app.cell(hide_code=True)
def _(
    completion_id,
    days_to_admin,
    first_completion_day,
    mo,
    order_day,
    reveal,
    selected_referral,
):
    mo.stop(not reveal.value)
    if completion_id is None:
        _text = "No admin_complete event in this extract. The interval is unknown."
    else:
        _text = f"First admin_complete · `{completion_id}` · {first_completion_day} minus {order_day} = **{days_to_admin} calendar days**."
    mo.md(f"**{selected_referral}** · {_text}")
    return


@app.cell(hide_code=True)
def _(mo, selected_referral):
    mo.stop(selected_referral != "RV2-0002153")
    january_check = mo.ui.checkbox(
        label="Which entries were recorded by January 10, 2025?"
    )
    january_check  # noqa: B018
    return (january_check,)


@app.cell(hide_code=True)
def _(history, january_check, mo):
    mo.stop(not january_check.value)
    _visible = [row for row in history if row["recorded_date"] <= "2025-01-10"]
    january_ids = [row["event_id"] for row in _visible]
    mo.vstack(
        [
            mo.md(
                "### Entries recorded through January 10 · RV2-0002153\nCompare these entries with the December extract above. Can you find EV00014159 here? This check leaves the main timeline and calculation alone."
            ),
            mo.ui.table(_visible, selection=None, pagination=False),
        ]
    )
    return (january_ids,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### 2. Bring your tested rule
    In **Writing Code You Can Trust**, copy just the definition starting
    with `def needs_review`, including its indented lines. Replace the whole
    placeholder line below. If you need a fresh start, use the recovery
    definition in the book. Run the cell and check all five cases.
    """)
    return


@app.cell
def _():
    needs_review = None
    return (needs_review,)


@app.cell
def _():
    review_cutoff = 5
    return (review_cutoff,)


@app.cell(hide_code=True)
def _(mo, needs_review):
    _failed = []
    if not callable(needs_review):
        _failed.append(
            "Replace the entire needs_review = None line with your saved definition."
        )
    else:
        for _days, _limit, _expected in [
            (5, 5, False),
            (8, 5, True),
            (8, 8, False),
            (6, 7, False),
            (None, 5, None),
        ]:
            try:
                _actual = needs_review(_days, _limit)
            except (NameError, TypeError) as _error:
                _failed.append(
                    f"Try needs_review({_days}, {_limit}) in a new cell. Check the {type(_error).__name__} before continuing."
                )
                break
            if _actual is not _expected:
                _failed.append(
                    f"Check what your function returns for {_days} days and cutoff {_limit}."
                )
    rule_ready = not _failed
    mo.md(" ".join(_failed) or "The rule passed the five practice checks.")
    return (rule_ready,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### 3. Write the message
    Extend the print cell below. Call `needs_review(days_to_admin, review_cutoff)`.
    Give your teammate a decision or explain why you cannot decide.
    Compare your answer with the check below it. Change the ID, then change
    only the cutoff. Restore five days before writing your note.
    """)
    return


@app.cell
def _(selected_referral):
    print(selected_referral)
    return


@app.cell(hide_code=True)
def _(
    days_to_admin,
    mo,
    needs_review,
    reveal,
    review_cutoff,
    rule_ready,
    selected_referral,
):
    mo.stop(not reveal.value or not rule_ready)
    _decision = needs_review(days_to_admin, review_cutoff)
    if _decision is None:
        _message = (
            "No decision. Completion date missing from this extract."
            if days_to_admin is None
            else "No decision returned for a known wait. Check the rule."
        )
    elif days_to_admin is None:
        _message = "Check the rule. An unknown interval cannot support a decision."
    else:
        _flag = "Flag for review" if _decision else "No flag"
        _message = f"{days_to_admin} days · {_flag}"
    mo.md(
        f"**Check your message** · {selected_referral} · {_message} · Cutoff {review_cutoff} days"
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### Source check

    Replace this text with your release, extract date, runtime, marimo version,
    referral and event IDs, dates, interval, review rule and decision.
    What remains open? Who or what would you consult next?
    Save, reopen and select your referral again before sharing.
    """)
    return


if __name__ == "__main__":
    app.run()
