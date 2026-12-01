import json
from pathlib import Path

import pytest

from src.hl7_parser import convert_pid


ROOT = Path(__file__).resolve().parent.parent

SOURCE = (
    ROOT / "datasets/hl7v2/patient_001.hl7"
).read_text(encoding="utf-8").rstrip("\r\n")

EXPECTED = json.loads(
    (
        ROOT / "examples/patient_001_expected.json"
    ).read_text(encoding="utf-8")
)


def test_expected_patient():

    result = convert_pid(SOURCE)

    assert result["status"] == "converted"
    assert result["patient"] == EXPECTED
    assert result["issues"] == []
    assert result["fhir_conformance"] == "not_checked"


def test_mapping_trace():

    trace = convert_pid(SOURCE)["mapping_trace"]

    assert sum(
        row["status"] == "mapped"
        for row in trace
    ) == 7

    assert any(
        row["source_field"] == "PID-1"
        and row["status"] == "intentionally_not_mapped"
        for row in trace
    )


def test_female_mapping():

    result = convert_pid(SOURCE[:-1] + "F")

    assert result["patient"]["gender"] == "female"


@pytest.mark.parametrize(
    "source, expected_issue",
    [
        (
            SOURCE.replace("19800515", "19800230"),
            "Invalid birth date"
        ),
        (
            SOURCE.replace("DEMO", "UNKNOWN"),
            "Unknown assigning authority"
        ),
        (
            SOURCE[:-1] + "X",
            "Unsupported administrative sex code"
        ),
        (
            SOURCE.replace("10001", ""),
            "Missing or unsupported PID-3 identifier"
        ),
        (
            SOURCE + "\rZCU|LOCAL",
            "Only one PID segment"
        ),
        (
            SOURCE.replace(
                "10001^^^DEMO^MR",
                "10001^^^DEMO^MR~20002^^^DEMO^MR"
            ),
            "Unsupported HL7 repetition"
        ),
        (
            SOURCE.replace("DOE^JOHN", "DOE^JOHN^PAUL"),
            "Missing or unsupported PID-5 name"
        ),
        (
            SOURCE + "|EXTRA",
            "Unmapped source field PID-9"
        ),
        (
            SOURCE.replace("^MR", "^OTHER"),
            "Unsupported identifier type"
        ),
        (
            SOURCE.replace("19800515", "1980"),
            "Invalid or unsupported birth date format"
        )
    ]
)
def test_rejected_inputs(source, expected_issue):

    result = convert_pid(source)

    assert result["status"] == "rejected"
    assert result["patient"] is None
    assert expected_issue in result["issues"][0]
