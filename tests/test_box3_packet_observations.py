"""Check the January packet evidence at its normal workbook entry point."""

import hashlib
import json
import runpy
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pytest

NOTEBOOK = (
    Path(__file__).resolve().parents[1]
    / "notebooks"
    / "riverside"
    / "box3_packet_observations.py"
)


@pytest.fixture(scope="module")
def evidence():
    _, cells = runpy.run_path(str(NOTEBOOK))["app"].run()
    return cells


def test_timing_uses_the_observed_boundaries_and_classification(evidence):
    rows = {row["packet_id"]: row for row in evidence["timing_results"].to_dicts()}
    assert set(rows) == {"OBS-01", "OBS-03"}
    for case, elapsed, touch, outside, efficiency in (
        ("OBS-01", 30, 6 + 3, 21, 100 * 6 / 30),
        ("OBS-03", 90, 4 + 2 + 8 + 6 + 3, 67, 100 * 6 / 90),
    ):
        assert rows[case]["elapsed_minutes"] == elapsed
        assert rows[case]["touch_minutes"] == touch
        assert rows[case]["outside_recorded_tasks_minutes"] == outside
        assert rows[case]["value_add_minutes"] == 6
        assert rows[case]["pce_percent"] == pytest.approx(efficiency)
    assert evidence["pce_pooled"].values.tolist() == pytest.approx([100 * 12 / 120])


def test_inspection_uses_packet_and_field_denominators(evidence):
    defect = evidence["defect_result"]
    assert defect.units == 6
    assert defect.opportunities == 18
    assert defect.defect_count == 4
    assert defect.defects_per_unit == pytest.approx(4 / 6)
    assert defect.dpmo == pytest.approx(1_000_000 * 4 / 18)
    inventory = {row["packet_id"]: row for row in evidence["inventory"].to_dicts()}
    assert len(inventory) == 8
    assert inventory["OBS-07"]["inspection_status"] == "Additional-verification route"
    assert inventory["OBS-08"]["timing_status"] == "Unresolved at cutoff"
    assert inventory["OBS-08"]["inspection_status"] == "Unresolved at cutoff"


def test_evidence_retains_inputs_and_result_hashes(evidence):
    with ZipFile(BytesIO(evidence["evidence_zip"])) as archive:
        verified = json.loads(archive.read("evidence.json"))["artifact_sha256"]
        assert set(verified) == {
            "inputs/defect_checks.csv",
            "inputs/packets.csv",
            "inputs/task_observations.csv",
            "inspection-counts.csv",
            "packet-inventory.csv",
            "packet-timing.csv",
            "results.json",
            "task-minutes.csv",
        }
        for name, digest in verified.items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == digest
