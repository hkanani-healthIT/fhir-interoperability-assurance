import json
import subprocess
import sys
from pathlib import Path

import pytest
from src.adt_parser import convert_adt

ROOT = Path(__file__).resolve().parent.parent
SOURCE = (ROOT / "datasets/hl7v2/adt_001.hl7").read_bytes().decode("ascii")
EXPECTED = json.loads((ROOT / "examples/patient_001_expected.json").read_text(encoding="utf-8"))
METADATA = json.loads((ROOT / "examples/adt_001_expected_metadata.json").read_text(encoding="utf-8"))


def test_patient_matches_v01():
    result = convert_adt(SOURCE)
    assert result["status"] == "partial"
    assert result["patient"] == EXPECTED
    assert result["issues"] == []
    assert result["fhir_conformance"] == "not_checked"


def test_metadata():
    result = convert_adt(SOURCE)
    for key, value in METADATA.items():
        assert result[key] == value


def test_accounting():
    rows = convert_adt(SOURCE)["field_accounting"]
    assert len(rows) == 25
    assert len({r["source_field"] for r in rows}) == len(rows)
    assert sum(r["status"] == "mapped" for r in rows) == 7
    assert {r["source_field"] for r in rows if r["status"] == "deferred_fhir_mapping"} == {"EVN-1", "EVN-2", "PV1-2", "PV1-3", "PV1-19"}
    assert {r["source_field"] for r in rows if r["status"] == "syntax_used"} == {"MSH-1", "MSH-2"}


@pytest.mark.parametrize("ending", ["\r", "\n", "\r\n"])
def test_line_endings(ending):
    assert convert_adt(SOURCE.replace("\r", ending))["patient"] == EXPECTED


@pytest.mark.parametrize("text, location", [
    ("", "message"),
    (SOURCE.replace("MSH|", "MSH*", 1), "MSH-1"),
    (SOURCE.replace(r"^~\&", r"^%\&", 1), "MSH-2"),
    (SOURCE.replace("|2.5.1", "|2.3"), "MSH-12"),
    (SOURCE.replace("ADT^A01^ADT_A01", "ADT^A03^ADT_A03"), "MSH-9"),
    (SOURCE.replace("|T|2.5.1", "|P|2.5.1"), "MSH-11"),
    (SOURCE.replace("|MSG001|", "||"), "MSH-10"),
    (SOURCE.replace("20261201100000", "20260230100000"), "MSH-7"),
    (SOURCE.replace("EVN|A01", "EVN|A03"), "EVN-1"),
    (SOURCE.replace("20261201095900", "20261201256000"), "EVN-2"),
    (SOURCE.replace("19800515", "19800230"), "PID"),
    (SOURCE.replace("PID|1", "PID|2"), "PID-1"),
    (SOURCE.replace("PV1|1|I", "PV1|1|O"), "PV1-2"),
    (SOURCE.replace("WARD1^ROOM2^BED3", "WARD1"), "PV1-3"),
    (SOURCE.replace("VISIT001^^^DEMO^VN", ""), "PV1-19"),
    (SOURCE.replace("PV1|1|I|WARD1^ROOM2^BED3||", "PV1|1|I|WARD1^ROOM2^BED3|EXTRA|"), "PV1-4"),
    (SOURCE + "ZCU|LOCAL\r", "message"),
    (SOURCE.replace("EVN|A01|20261201095900\r", ""), "message"),
    (SOURCE.replace("PID|1", "PID|1|\rPID|1"), "message"),
    (SOURCE + "\r", "message"),
    ("\x0b" + SOURCE + "\x1c\r", "message"),
])
def test_rejected(text, location):
    result = convert_adt(text)
    assert result["status"] == "rejected"
    assert result["patient"] is None
    assert result["issues"][0]["location"] == location


def test_cli_rejected_removes_previous_patient(tmp_path):
    cmd = [sys.executable, "-m", "src.adt_parser"]
    good = subprocess.run(cmd + [str(ROOT / "datasets/hl7v2/adt_001.hl7"), "--out-dir", str(tmp_path)], cwd=ROOT, capture_output=True, text=True)
    assert good.returncode == 0, good.stderr
    assert (tmp_path / "adt_001_patient.json").exists()
    bad = subprocess.run(cmd + [str(ROOT / "datasets/hl7v2/adt_002_invalid_version.hl7"), "--out-dir", str(tmp_path)], cwd=ROOT, capture_output=True, text=True)
    assert bad.returncode == 1, bad.stderr
    assert not (tmp_path / "adt_001_patient.json").exists()
    report = json.loads((tmp_path / "adt_001_assurance.json").read_text(encoding="utf-8"))
    assert report["issues"][0]["location"] == "MSH-12"
