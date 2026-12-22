import marimo

__generated_with = "0.26.1"
app = marimo.App()


@app.cell(hide_code=True)
def _():
    import sys

    import marimo as mo

    runtime = (
        "in this browser"
        if sys.platform == "emscripten"
        else "in a Python process outside this browser"
    )
    mo.md(f"""
    # Three referrals
    Riverside 2.0.0 · Initial extract through December 31, 2025 · Practice 1

    Python is running {runtime} with marimo {mo.__version__}.

    | Referral | Days from order to administrative completion |
    |---|---:|
    | RV2-0002006 | 2 |
    | RV2-0002018 | 5 |
    | RV2-0002153 | 8 |

    Predict the mean. Run the cell below. Change 8 to 18 and run it again.
    Save your change and reopen your copy. Then restore the original 8.
    """)
    return


@app.cell
def _():
    (2 + 5 + 8) / 3
    return


if __name__ == "__main__":
    app.run()
