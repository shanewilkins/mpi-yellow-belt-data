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
    # Writing Code You Can Trust
    Riverside 2.0.0 · Initial extract through December 31, 2025

    ### 1. Change the rule once
    These are the three selected neurology waits from order to administrative
    completion, in calendar days. Predict the count at five days and at eight.
    Edit only `review_cutoff`, run the cell, then restore five.

    The remaining examples are practice cases. The final rule starts blank.
    Work in the supplied cells and keep one definition of each name.
    """)
    return


@app.cell
def _():
    waits = [2, 5, 8]
    return (waits,)


@app.cell
def _():
    review_cutoff = 5
    return (review_cutoff,)


@app.cell
def _(review_cutoff, waits):
    review_count = 0
    for _wait in waits:
        if _wait > review_cutoff:
            review_count = review_count + 1
    review_count
    return (review_count,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### 2. Test the promise
    Review a known wait only when it exceeds the supplied cutoff.
    Before looking at the definition, write down the answers for (5, 5),
    (8, 5), (8, 8), (6, 5) and (6, 7). The wait comes first.
    Which two calls isolate the effect of changing the cutoff?

    Compare the results with your predictions. Open the code of the
    `draft_review` definition below and repair it. Keep the calls unchanged.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    def draft_review(days, cutoff):
        return days > 5

    mo.md(
        "**Draft definition.** Open this cell's code after predicting the five answers."
    )
    return (draft_review,)


@app.cell
def _(draft_review):
    draft_review(5, 5)
    return


@app.cell
def _(draft_review):
    draft_review(8, 5)
    return


@app.cell
def _(draft_review):
    draft_review(8, 8)
    return


@app.cell
def _(draft_review):
    draft_review(6, 5)
    return


@app.cell
def _(draft_review):
    draft_review(6, 7)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### 3. Follow the return value
    After the repair, change `review_cutoff` to 8. Compare the count above
    with the one below. Restore 5. In the draft, temporarily misspell `cutoff`
    as `cutof` on the return line only. Read the error and repair the name.

    Then change the first argument of the last call above from `6` to `None`.
    Why did the comparison fail? Restore `6`. Keep the draft for comparison.
    """)
    return


@app.cell
def _(draft_review, review_cutoff, waits):
    draft_count = 0
    for _days in waits:
        if draft_review(_days, review_cutoff):
            draft_count = draft_count + 1
    draft_count
    return (draft_count,)


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### 4. Write your own rule
    Replace the **whole** line `needs_review = None` with your own function
    definition. Give it two parameters, `days` and `cutoff`, in that order.
    Return `True` when a known wait exceeds the cutoff and `False` otherwise.
    If the wait is missing, return `None`. Leave zero-day waits in the calculation.

    The practice checks run when you run your definition. Add a cell of your
    own to try a case the five checks leave out.
    """)
    return


@app.cell
def _():
    needs_review = None
    return (needs_review,)


@app.cell(hide_code=True)
def _(mo, needs_review):
    _cases = [
        (5, 5, False),
        (8, 5, True),
        (8, 8, False),
        (6, 7, False),
        (None, 5, None),
    ]
    _rows = []
    _feedback = []
    if not callable(needs_review):
        _feedback.append("Write the definition in place of the whole placeholder line.")
    else:
        for _days, _limit, _expected in _cases:
            try:
                _actual = needs_review(_days, _limit)
            except (NameError, TypeError) as _error:
                _feedback.append(
                    f"Check the call with {_days} and {_limit}. Python reported `{type(_error).__name__}`. Try that call in a cell to see where it stopped."
                )
                continue
            _ok = _actual is _expected
            _rows.append(
                f"| {_days} | {_limit} | `{_expected}` | `{_actual!r}` | {'Pass' if _ok else 'Check'} |"
            )
            if not _ok:
                if _days is None:
                    _feedback.append(
                        "The interval is missing. What evidence would justify a definite decision?"
                    )
                elif _actual is None:
                    _feedback.append(
                        "Check whether the function returns its answer or only prints it."
                    )
                elif _days == _limit:
                    _feedback.append(
                        f"Trace both arguments when the wait and cutoff are {_days}. Does equality earn a review?"
                    )
                else:
                    _feedback.append(
                        f"Follow the cutoff {_limit} into the comparison for {_days} days."
                    )
    _message = (
        " ".join(_feedback)
        or "Five checks passed. What happens for a known wait of zero days?"
    )
    _table = (
        "| Days | Cutoff | Expected | Returned | Check |\n|---:|---:|---|---|---|\n"
        + "\n".join(_rows)
    )
    mo.md((_table + "\n\n" if _rows else "") + _message)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    ### 5. Save the evidence
    The practice batch below adds a missing interval and a same-day completion.
    Predict the reviews and the number left undecided. Change the cutoff above
    to 8 and restore 5. Revise the note, save your source and reopen it.
    Rerun the checks before carrying the definition into the investigation.
    """)
    return


@app.cell
def _():
    practice_waits = [2, 5, 8, None, 0]
    return (practice_waits,)


@app.cell(hide_code=True)
def _(mo, needs_review, practice_waits, review_cutoff):
    mo.stop(not callable(needs_review))
    _reviews = 0
    _unknown = 0
    for _wait in practice_waits:
        try:
            _answer = needs_review(_wait, review_cutoff)
        except (TypeError, NameError) as _error:
            mo.stop(
                True,
                mo.md(
                    f"Repair the {type(_error).__name__} above before counting the batch."
                ),
            )
        if _answer is None:
            _unknown += 1
        elif _answer:
            _reviews += 1
    mo.md(
        f"**Reviews** {_reviews} · **Undecided** {_unknown} · **Cutoff** {review_cutoff} days"
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    **My note.** Replace this sentence with the rule, one call that exposed
    the faulty cutoff, the repair and the difference between a missing wait
    and a wait of zero days.
    """)
    return


if __name__ == "__main__":
    app.run()
