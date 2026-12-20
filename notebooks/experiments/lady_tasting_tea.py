"""Explore an exact randomization distribution and a seeded estimate of its tail."""

import marimo

app = marimo.App(width="medium")


@app.cell
def _():
    import json
    from importlib.metadata import version
    from itertools import combinations
    from platform import python_version

    import marimo as mo
    import numpy as np
    from scipy.stats import hypergeom, norm

    return combinations, hypergeom, json, mo, norm, np, python_version, version


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    # Lady Tasting Tea

    Eight cups are served. Four are milk-first and four are tea-first. The
    taster labels exactly four cups milk-first. Before calculating, predict
    how often a taster with no ability to distinguish the two preparations
    would get all four right.

    **Null model.** Hold fixed the four actual milk-first cups. Each set of
    four labels is equally likely. Score a set by the number of milk-first
    cups it correctly labels. Count outcomes **at least as high** as the
    observed score of four. This is a one-sided upper tail.
    """)
    return


@app.cell
def _(combinations, hypergeom, mo):
    cups = tuple(range(1, 9))
    milk_first = {1, 2, 3, 4}
    label_sets = list(combinations(cups, 4))
    scores = [len(milk_first.intersection(labels)) for labels in label_sets]
    assignments = [
        {"assignment_id": index, "milk_first_labels": list(labels), "score": score}
        for index, (labels, score) in enumerate(
            zip(label_sets, scores, strict=True), start=1
        )
    ]
    observed_score = 4
    score_counts = [
        {"score": score, "assignments": scores.count(score)} for score in range(5)
    ]
    exact_hits = sum(score >= observed_score for score in scores)
    exact_tail = exact_hits / len(assignments)
    reference_tail = float(hypergeom.sf(observed_score - 1, 8, 4, 4))
    mo.vstack(
        [
            mo.md(
                f"## Enumerate assignments\n"
                f"**Exact tail: {exact_hits}/{len(assignments)} = {exact_tail:.6f}.** "
                "All four labels must match to reach the observed score. "
                f"The hypergeometric upper-tail calculation gives {reference_tail:.6f}."
            ),
            mo.ui.table(score_counts, selection=None),
            mo.accordion(
                {"Inspect all 70 assignments": mo.ui.table(assignments, selection=None)}
            ),
        ]
    )
    return (
        assignments,
        cups,
        exact_hits,
        exact_tail,
        milk_first,
        observed_score,
        reference_tail,
        score_counts,
        scores,
    )


@app.cell
def _(mo):
    first_seed = mo.ui.dropdown(
        options={"37": 37, "2026": 2026, "112": 112}, value="37", label="First seed"
    )
    second_seed = mo.ui.dropdown(
        options={"37": 37, "2026": 2026, "112": 112}, value="2026", label="Second seed"
    )
    mo.vstack(
        [
            mo.md("""
            ## Estimate the same tail by simulation

            Each draw selects one of the 70 sets uniformly. Sets can recur
            across draws. The estimate is the fraction of sampled sets whose
            score is at least four. Compare the first 100, 1,000 and 10,000
            draws from each seed. Try matching the seeds, then changing one.
            A small simulation can produce zero hits even though the exact
            tail is positive.
            """),
            mo.hstack([first_seed, second_seed], justify="start"),
        ]
    )
    return first_seed, second_seed


@app.cell
def _(assignments, exact_tail, first_seed, mo, np, observed_score, scores, second_seed):
    sizes = (100, 1000, 10000)
    score_array = np.array(scores)
    simulations = []
    checkpoint_table = []
    sampled_rows = []
    for run_label, seed in (("First", first_seed.value), ("Second", second_seed.value)):
        rng = np.random.Generator(np.random.PCG64(seed))
        sampled_indices = rng.integers(0, len(assignments), size=sizes[-1])
        hits = np.cumsum(score_array[sampled_indices] >= observed_score)
        checkpoints = [
            {
                "draws": n,
                "tail_hits": int(hits[n - 1]),
                "estimate": float(hits[n - 1] / n),
            }
            for n in sizes
        ]
        simulations.append(
            {
                "run": run_label,
                "seed": seed,
                "sampled_assignment_ids": (sampled_indices + 1).tolist(),
                "checkpoints": checkpoints,
            }
        )
        checkpoint_table.extend(
            {"run": run_label, "seed": seed, **row, "exact_tail": exact_tail}
            for row in checkpoints
        )
        if run_label == "First":
            sampled_rows = [
                {"draw": order, **assignments[index]}
                for order, index in enumerate(sampled_indices[:12].tolist(), 1)
            ]
    mo.vstack(
        [
            mo.ui.table(checkpoint_table, selection=None),
            mo.md(
                "First 12 draws from the first seed. The download retains every draw."
            ),
            mo.ui.table(sampled_rows, selection=None),
            mo.md("""
            Compare the estimates with the exact tail. Explain why they can
            differ across seeds, and why increasing the number of draws
            reduces sampling variation without guaranteeing that every
            successive estimate moves closer to the exact answer.
            """),
        ]
    )
    return (simulations,)


@app.cell
def _(mo, norm):
    standard_normal = {
        "z": 1.0,
        "lower_tail": float(norm.cdf(1.0)),
        "upper_tail": float(norm.sf(1.0)),
    }
    mo.md(
        f"## Another tail calculation\n"
        f"For a standard normal variable, the area at or below z = 1 is "
        f"**{standard_normal['lower_tail']:.4f}** and the area above z = 1 is "
        f"**{standard_normal['upper_tail']:.4f}**. "
        "Choose the tail from the question. The tea calculation uses the "
        "finite assignment distribution shown above."
    )
    return (standard_normal,)


@app.cell
def _(
    assignments,
    cups,
    exact_hits,
    exact_tail,
    json,
    milk_first,
    mo,
    observed_score,
    python_version,
    reference_tail,
    score_counts,
    simulations,
    standard_normal,
    version,
):
    evidence = {
        "cup_ids": list(cups),
        "actual_milk_first_cups": sorted(milk_first),
        "null_model": "Uniform sets of four labels among eight cups",
        "statistic": "Count of correctly labeled milk-first cups",
        "tail": "score >= observed_score",
        "observed_score": observed_score,
        "assignments": assignments,
        "score_counts": score_counts,
        "exact": {
            "tail_hits": exact_hits,
            "assignments": len(assignments),
            "tail": exact_tail,
        },
        "hypergeometric_tail": reference_tail,
        "simulation": {
            "generator": "numpy.random.Generator(numpy.random.PCG64(seed))",
            "sampling": "Uniform integer assignment IDs, with replacement across draws",
            "runs": simulations,
        },
        "standard_normal_example": standard_normal,
        "software_versions": {
            "python": python_version(),
            **{name: version(name) for name in ("numpy", "scipy", "marimo")},
        },
    }
    mo.download(
        json.dumps(evidence, indent=2),
        filename="lady-tasting-tea-evidence.json",
        label="Download assignments and seeded draws",
    )
    return (evidence,)


if __name__ == "__main__":
    app.run()
