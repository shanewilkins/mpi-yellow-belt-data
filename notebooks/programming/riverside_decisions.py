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
    # Decisions and Repetition
    Riverside 2.0.0 · Initial extract through December 31, 2025

    **How many referrals will someone have to review?** Batch A contains three
    selected neurology waits from order to administrative completion, in calendar
    days. In order, the referrals are RV2-0002006, RV2-0002018 and RV2-0002153.
    Batch B and the final exercise are invented for practice.

    Run the notebook. Change each name where it's defined. The last count starts
    at zero so you have a place to write your own loop.

    ### 1. One decision
    Predict the answer for 4, 5 and 6 days before trying each value.
    Leave `days` at 5. Which question does `>` answer?
    """)
    return


@app.cell
def _():
    days = 5
    return (days,)


@app.cell
def _(days):
    days > 5
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### 2. Who gets a review?
    At five days change `>` to `>=` in the **if** line below.
    Compare the message with the answer above. Which referral qualifies
    under the new rule? Restore `>` before continuing.
    """)
    return


@app.cell
def _(days):
    if days > 5:
        decision = "Review"
    else:
        decision = "No review"
    decision
    return (decision,)


@app.cell(hide_code=True)
def _(days, decision, mo):
    if days != 5:
        _hint = "Try the boundary itself. Set days to 5."
    elif decision == "Review":
        _hint = "At least five includes day five. The earlier comparison still asks about over five."
    else:
        _hint = "Over five leaves the five-day referral out. Try including it, then restore the rule."
    mo.md(_hint)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### 3. Trace both batches
    Make three columns on paper for the wait, the decision and the count so far.
    Trace both batches before you open the check. Switch `waits` from `batch_a`
    to `batch_b`. How many times did you see 7? Return to `batch_a`.
    """)
    return


@app.cell
def _():
    batch_a = [2, 5, 8]
    batch_b = [1, 7, 7]
    return batch_a, batch_b


@app.cell
def _(batch_a):
    waits = batch_a
    return (waits,)


@app.cell
def _(waits):
    for _wait in waits:
        print(_wait)
    return


@app.cell(hide_code=True)
def _(mo, waits):
    _count = 0
    _rows = []
    for _days in waits:
        if _days > 5:
            _count += 1
        _rows.append(f"| {_days} | {_days > 5} | {_count} |")
    mo.accordion(
        {
            "Check my paper trace for the selected batch": mo.md(
                "| Days | Over five? | Count so far |\n|---:|:---:|---:|\n"
                + "\n".join(_rows)
            )
        }
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### 4. Where does the count start?
    Run the count twice on each batch. Then move `review_count = 0`
    just inside the loop, above the `if` and lined up with it.
    Which batch exposes the mistake? Restore the line above the loop.
    The check uses the original **over five** rule.
    """)
    return


@app.cell
def _(waits):
    review_count = 0
    for _wait in waits:
        if _wait > 5:
            review_count = review_count + 1
    review_count
    return (review_count,)


@app.cell(hide_code=True)
def _(mo, review_count, waits):
    if waits == [1, 7, 7] and review_count == 1:
        _hint = "One review is missing. What was the count just before you tested the second seven?"
    elif waits == [2, 5, 8] and review_count == 2:
        _hint = "Check whether you included the five-day wait."
    elif review_count != sum(_w > 5 for _w in waits):
        _hint = "Compare the count with your paper trace. Find the first disagreement."
    elif waits == [2, 5, 8]:
        _hint = (
            "One review agrees with batch A. Does the same code count both sevens in B?"
        )
    else:
        _hint = "The count agrees with the trace. Rerun this cell's calculation and compare."
    mo.md(_hint)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### 5. Your turn
    Count referrals waiting **at least six calendar days**. Write your loop
    between the two lines in the count cell. Run it twice.
    Test `[6]` and `[9, 4]` separately by editing the input cell, then restore
    `[6, 9, 6, 4, 7]`. Revise the note below. Save and reopen your work.
    """)
    return


@app.cell
def _():
    trial_waits = [6, 9, 6, 4, 7]
    return (trial_waits,)


@app.cell
def _(trial_waits):
    trial_count = 0
    trial_count
    return (trial_count,)


@app.cell(hide_code=True)
def _(mo, trial_count, trial_waits):
    if trial_waits not in ([6, 9, 6, 4, 7], [6], [9, 4]):
        _hint = "Use one of the three practice lists for feedback."
    elif trial_count == 0 and trial_waits == [6, 9, 6, 4, 7]:
        _hint = "Start your loop below the zero. Leave the last line outside the loop."
    elif trial_count != sum(_d >= 6 for _d in trial_waits):
        if trial_waits == [6] or (trial_count == 2 and trial_waits == [6, 9, 6, 4, 7]):
            _hint = "Does exactly six qualify? Read the words “at least” again."
        elif trial_waits == [9, 4]:
            _hint = (
                "The nine qualifies. What happened to its mark when you reached four?"
            )
        else:
            _hint = "Check the starting count and give each qualifying referral its own mark."
    elif trial_waits == [6, 9, 6, 4, 7]:
        _hint = "Four reviews agree. Check the shorter lists before you sign your note."
    else:
        _hint = "One review agrees. Restore the full list after both short checks."
    mo.md(_hint)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    **My note.** Replace this sentence with the rule, the count, what happened
    at exactly six days and the result of running the calculation again.
    """)
    return


if __name__ == "__main__":
    app.run()
