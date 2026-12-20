# Yellow Belt course materials

This repository owns Riverside's simulation, evidence definitions, documentation, investigation starters, and FLO model.
The book and the student checkout use the same course revision.
The `book-2026-12-17.1` snapshot includes the weekly CSV and uses the existing preview archives.
It supports the verified Riverside workflow; it is not a claim that the entire Yellow Belt curriculum is ready for teaching.

## Student workspace

Clone the preview tag and prepare its locked environment:

```console
git clone --branch book-2026-12-17.1 https://github.com/shanewilkins/mpi-yellow-belt-data.git
cd mpi-yellow-belt-data
uv sync --locked --extra learner --no-dev
```

Obtain the selected dated evidence archive explicitly from the [preview release](https://github.com/shanewilkins/mpi-yellow-belt-data/releases/tag/v0.1.0a1).
Begin with `riverside-initial.zip`; later extracts remain separate investigation stages.
The small `releases/riverside/learner-stages.json` index pins each archive's checksum.
Initial archives contain only the initial six tables, supporting notes, and starter, excluding later extracts and contributor truth.

```console
uv run --locked --extra learner --no-dev mpi-yellow-belt-data prepare riverside --dataset-version 2.0.0 --archive /path/to/riverside-initial.zip --output work/riverside/initial
uv run --locked --extra learner --no-dev marimo edit work/riverside/initial/investigate.py
```

Edit your personal copy under `work/` and save it in marimo.
Close and reopen the same file to continue.
Keep supplied evidence unchanged; place transformed tables and outputs beside your personal investigation.
The [Riverside intake packet](docs/riverside/intake_packet/README.md) supplies the scope brief, stakeholder accounts, pilot inputs, and observation CSVs for the later intake investigation. Open it from the course checkout alongside your prepared archive.
An absent recorded event does not prove that an activity never happened.
The initial, investigation, and follow-up extracts are cumulative populations, not independent batches to concatenate.

After the environment and evidence are prepared, use `uv run --offline --locked --extra learner --no-dev` for offline work.
Setup requires package access or a populated cache; opening a notebook never fetches or regenerates evidence.

## Riverside Yellow Belt smoke test

From a course checkout containing the worked Riverside intake model and smoke
script, sync the locked learner environment and ensure Node.js 26 is on
`PATH` for FLO rendering. Then run against the pinned initial archive:

```console
uv run --offline --locked --extra learner --no-dev python scripts/check_yb_journey.py /path/to/riverside-initial.zip
```

The check prepares the archive in a temporary workspace, reports the three
AP17 hand checks and their source event IDs, regenerates both diagrams, and
round-trips the administrative-completion step mapping and rework edge.
The three referrals are worked checks. The Chapter 26 cohort analysis requires
its own eligibility and follow-up rules.

Add `--output /path/to/new-box3-folder` to retain the observation table,
evidence manifest, diagrams, and A3 reference. Rerun with
`--verify /path/to/new-box3-folder/box3-evidence.json` to compare the
regenerated selection, results, and model revision and verify the saved table.
The check also reproduces the introductory two-day referral separately and
reports the completed-packet stage product and observed first-pass fraction
for each practice route.

## Box 3 packet yield

The [Box 3 companion](notebooks/riverside/box3_packet_yield.py) uses the January
packet and attempt fixtures to report stage first-pass counts, rolled yield and
observed end-to-end first-pass success using `lss4py.route_yield` in the locked
learner environment.

```console
uv run --locked --extra learner --no-dev marimo edit notebooks/riverside/box3_packet_yield.py
```

The current checkout pins lss4py 0.2.3. The smoke script also checks the route
results with an independent calculation.

## Box 3 deadline follow-up

The [deadline companion](notebooks/riverside/box3_deadline_followup.py) uses six
synthetic referrals to practice as-of classification and the mature,
evaluable denominator using `lss4py.deadline_followup`.

```console
uv run --locked --extra learner --no-dev marimo edit notebooks/riverside/box3_deadline_followup.py
```

The due dates and coverage declarations are provided in
[the hand-check fixture](docs/riverside/intake_packet/deadline-followup.csv).
The exercise uses recording dates for the promise and retains occurrence dates
for review.

## Box 3 packet timing and first-inspection defects

Open the [packet observations companion](notebooks/riverside/box3_packet_observations.py)
to hand-check elapsed time, recorded touch time and process-cycle efficiency
for the two timed packets. Count first-inspection defects across the completed
standard route and compare the per-packet and per-opportunity denominators.
The evidence download retains all eight packet boundaries, the task and field
records, explicit inclusion status, and calculated results.

```console
uv run --locked --extra learner --no-dev marimo edit notebooks/riverside/box3_packet_observations.py
```

## Box 3 summaries and displays

Prepare the pinned initial archive as shown above. Then open the
[summaries and displays companion](notebooks/riverside/box3_summaries_and_displays.py)
against that workspace:

```console
uv run --locked --extra learner --no-dev marimo edit notebooks/riverside/box3_summaries_and_displays.py -- -workspace work/riverside/initial
```

The notebook compares pooled and specialty elapsed times, displays monthly
medians, pairs daily order volume with observed mean elapsed time, and ranks
the recorded complaint themes. On the pinned initial archive, the January–November
2025 all-specialty cohort has **90,751 eligible referrals**, **75,930 with a
recorded completion**, and **14,821 unresolved** at the December 31 cutoff.

Download and extract the ZIP, then open `box3.md` for the A3 handoff. Its
relative links lead to the referral and completion event IDs, cohort summary,
evidence manifest, and both diagrams. The bundled AP17 neurology model is the
worked example for the `admin_complete` → `administrative_completion` mapping.
The cohort tables and charts cover all eligible specialties.

## Lady Tasting Tea

Open the [Lady Tasting Tea investigation](notebooks/experiments/lady_tasting_tea.py)
to enumerate the exact null distribution and compare it with seeded randomization.
The download retains the 70 label assignments, both seeds, the ordered draws,
and the calculation and software details.

```console
uv run --locked --extra learner --no-dev marimo edit notebooks/experiments/lady_tasting_tea.py
```

## Riverside lookup study

Open the [t-comparison workbook](notebooks/experiments/riverside_t_comparisons.py)
to work through matched, one-sample, and independent coordinator comparisons.
The download contains the constructed records, study protocol, match IDs,
quality counts, interval and test results, and the precision example.

```console
uv run --locked --extra learner --no-dev marimo edit notebooks/experiments/riverside_t_comparisons.py
```

## Riverside monitoring

Open the [monitoring workbook](notebooks/experiments/riverside_monitoring.py)
to interpret supplied X-bar/R and p charts using constructed examples.
Answer the prompts first, then open each instructor check and inspect the
downloaded ZIP for the inputs, Phase I baseline IDs, point limits and flags,
and SVG charts.

```console
uv run --locked --extra learner --no-dev marimo edit notebooks/experiments/riverside_monitoring.py
```

## Backups and updates

Ignored personal work is not backed up by upstream Git.
Export it to a separate backup location:

```console
uv run --locked --extra learner --no-dev mpi-yellow-belt-data export-work work/riverside/initial --output /path/to/backups/riverside-initial.zip
```

The export records course/evidence identities, original input hashes, and current personal-file hashes.
It refuses existing destinations and symlinks.
Keep backups outside the checkout and test that you can reopen your saved notebook.
For a course update, clone the new tag beside the old checkout, set up its environment, and prepare its selected evidence into a new work directory.
Transfer personal work deliberately and retain the prior workspace and backup.
Do not replace an active investigation with `git pull` or overwrite it with a new starter.
Prepare investigation/follow-up archives into separate directories as they become available.

## Maintainer boundaries

The base package provides typed Pydantic authoring contracts, discovery, and integrity checks without notebook/numerical/table-validation imports.
The optional validation capability adds Pandera/Polars table acceptance; generation validates before exposing completed output.
Small v1 evidence is packaged; bulk v2 data and stage ZIPs remain outside ordinary Git source and the wheel.
The adopted v2 manifest is unchanged; regenerated provenance is distinct from that adopted identity.
See [contract scope](docs/contracts.md) and the [Riverside dictionary](docs/riverside/data_dictionary.md).

## Weekly export example

Run the weekly cleanup example from the root of this checkout.
The synthetic input is `data/riverside_weekly.csv`.
The example writes `data/riverside_cleaned.csv` beside it.
You can run it before preparing the Riverside investigation archives.
