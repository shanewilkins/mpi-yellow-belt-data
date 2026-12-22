import marimo

__generated_with = "0.26.1"
app = marimo.App()


@app.cell(hide_code=True)
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    # Thinking in Python
    Riverside 2.0.0 · Initial extract through December 31, 2025 · Selected referrals

    **Can you tell how many referrals went into a mean of five days?**
    Run the notebook. Work through the numbered experiments in order.
    Edit each name where you find it, so that only one cell defines it.
    The instructions and practice checks are supplied.

    ### 1. A correction
    The interval runs from order to administrative completion.
    Predict the effect of changing the first wait from 2 to 5.
    Run the edited cell, check the total and mean, then restore 2.

    | Referral | Calendar days |
    |---|---:|
    | RV2-0002006 | 2 |
    | RV2-0002018 | 5 |
    | RV2-0002153 | 8 |
    """)
    return


@app.cell
def _():
    first_wait = 2
    second_wait = 5
    third_wait = 8
    return first_wait, second_wait, third_wait


@app.cell
def _(first_wait, second_wait, third_wait):
    total_days = first_wait + second_wait + third_wait
    total_days  # noqa: B018
    return (total_days,)


@app.cell
def _(total_days):
    total_days / 3
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### 2. Two meanings of plus
    Predict the result of adding the two quoted values. Compare it with 2 + 8.
    In the last cell of this experiment, temporarily replace `int(days_text)`
    with `days_text`. Read the error, then repair it. Leave the ID intact.
    """)
    return


@app.cell
def _():
    referral_id = "RV2-0002153"
    days_text = "8"
    referral_id  # noqa: B018
    return days_text, referral_id


@app.cell
def _(days_text):
    "2" + days_text
    return


@app.cell
def _(days_text):
    2 + int(days_text)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### 3. Who waited eight days?
    Predict which wait and ID you will get for position 2.
    Try 0, 1 and 3. Repair the error by restoring 2.

    ### 4. One more referral
    Append **RV2-0002177** and its **5** days by editing the two lists below.
    Before running the cell, predict the new total, count and mean.
    Check each result. The written note under the calculation is yours to revise.
    """)
    return


@app.cell
def _(first_wait, second_wait, third_wait):
    referral_ids = ["RV2-0002006", "RV2-0002018", "RV2-0002153"]
    waits = [first_wait, second_wait, third_wait]
    return referral_ids, waits


@app.cell
def _():
    position = 2
    return (position,)


@app.cell
def _(position, referral_ids):
    referral_ids[position]
    return


@app.cell
def _(position, waits):
    waits[position]
    return


@app.cell
def _(waits):
    days_in_batch = sum(waits)
    days_in_batch  # noqa: B018
    return (days_in_batch,)


@app.cell
def _(waits):
    referral_count = len(waits)
    referral_count  # noqa: B018
    return (referral_count,)


@app.cell
def _(days_in_batch, referral_count):
    mean_days = days_in_batch / referral_count
    mean_days  # noqa: B018
    return (mean_days,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    **My note.** The three selected neurology referrals took a total of 15 days.
    Their mean was five calendar days from order to administrative completion.
    """)
    return


@app.cell(hide_code=True)
def _(mean_days, mo, referral_ids, waits):
    _ids = ["RV2-0002006", "RV2-0002018", "RV2-0002153", "RV2-0002177"]
    if len(waits) != len(referral_ids):
        _hint = "Count the IDs and waits separately. Which list still needs an entry?"
    elif referral_ids == _ids[:3] and waits == [2, 5, 8]:
        _hint = "You have the original three. Predict what a fourth wait of five days will do."
    elif referral_ids != _ids or waits != [2, 5, 8, 5]:
        _hint = "Compare each ID and wait with the source, in order. Did you restore the first wait?"
    elif mean_days != 5:
        _hint = "Check the divisor. How many waits did you add?"
    else:
        _hint = "Four referrals, twenty days, same mean. Does your written note agree?"
    mo.md(_hint)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### 5. Your turn
    Use the same interval for these three selected cardiology referrals.

    | Referral | Calendar days |
    |---|---:|
    | RV2-0002015 | 5 |
    | RV2-0002096 | 13 |
    | RV2-0002103 | 1 |

    Replace the zero in the second cell with your own expression for the mean.
    Change only the input list to try a hypothetical fourth wait of five days.
    Restore the three supplied values. Add a note giving the count, total,
    mean, unit and limits of the claim. Save and reopen your work.
    """)
    return


@app.cell
def _():
    cardiology_waits = [5, 13, 1]
    return (cardiology_waits,)


@app.cell
def _(cardiology_waits):
    cardiology_mean = 0
    cardiology_mean  # noqa: B018
    return (cardiology_mean,)


@app.cell(hide_code=True)
def _(cardiology_mean, cardiology_waits, mo):
    if cardiology_waits not in ([5, 13, 1], [5, 13, 1, 5]):
        _hint = "Check the three source values and the optional practice value."
    elif cardiology_mean == 0:
        _hint = "The zero marks where your expression goes."
    elif cardiology_mean != sum(cardiology_waits) / len(cardiology_waits):
        _hint = "Check the total and count by hand. Does the divisor come from the same list?"
    elif len(cardiology_waits) == 4:
        _hint = (
            "The four-wait check agrees. Remove the hypothetical wait before reporting."
        )
    else:
        _hint = "The three-wait result agrees. Test a fourth wait before trusting the calculation."
    mo.md(_hint)
    return


if __name__ == "__main__":
    app.run()
