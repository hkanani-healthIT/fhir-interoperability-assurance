from html import escape
import json
import re
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

# Configured identifier namespaces
NAMESPACES = {
    "DEMO": "https://example.org/demo/mrn"
}

# Supported demonstration terminology mappings
GENDERS = {
    "M": "male",
    "F": "female",
    "O": "other",
    "U": "unknown"
}


def convert_pid(text):
    trace = []

    try:
        # Remove trailing file line endings
        segment = text.rstrip("\r\n")

        # Confirm that only one segment is provided
        if "\r" in segment or "\n" in segment:
            raise ValueError(
                "Only one PID segment is supported"
            )

        fields = segment.split("|")

        if fields[0] != "PID":
            raise ValueError("Expected PID segment")

        if len(fields) < 9:
            raise ValueError("Missing expected PID fields")

        # Detect populated fields outside our supported scope
        for index, value in enumerate(fields[1:], start=1):
            if value and index not in {1, 3, 5, 7, 8}:
                raise ValueError(
                    f"Unmapped source field PID-{index}"
                )

        # Reject unsupported HL7 syntax
        if any(c in segment for c in ("~", "&", "\\", '"')):
            raise ValueError(
                "Unsupported HL7 repetition, subcomponent, "
                "escape or null syntax"
            )

        # Extract identifier and name components
        identifier = fields[3].split("^")
        name = fields[5].split("^")

        # Validate patient identifier
        if len(identifier) != 5 or not identifier[0]:
            raise ValueError(
                "Missing or unsupported PID-3 identifier"
            )

        if identifier[1] or identifier[2]:
            raise ValueError(
                "Unsupported identifier check digit or scheme"
            )

        if identifier[3] not in NAMESPACES:
            raise ValueError("Unknown assigning authority")

        if identifier[4] != "MR":
            raise ValueError("Unsupported identifier type")

        # Validate patient name
        if len(name) != 2 or not all(name):
            raise ValueError(
                "Missing or unsupported PID-5 name"
            )

        # Validate and transform date of birth
        if not re.fullmatch(r"[0-9]{8}", fields[7]):
            raise ValueError(
                "Invalid or unsupported birth date format"
            )

        try:
            birth_date = datetime.strptime(
                fields[7], "%Y%m%d"
            ).date().isoformat()

        except ValueError:
            raise ValueError("Invalid birth date") from None

        # Validate administrative sex code
        if fields[8] not in GENDERS:
            raise ValueError(
                "Unsupported administrative sex code"
            )

        namespace = NAMESPACES[identifier[3]]
        gender = GENDERS[fields[8]]

        identifier_type = {
            "coding": [
                {
                    "system": "http://terminology.hl7.org/CodeSystem/v2-0203",
                    "code": "MR",
                    "display": "Medical record number"
                }
            ]
        }
        # Generate a human-readable FHIR narrative
        narrative = {
            "status": "generated",
            "div": (
                '<div xmlns="http://www.w3.org/1999/xhtml">'
                f'<p>Patient: {escape(name[1])} {escape(name[0])}</p>'
                f'<p>Medical record number: {escape(identifier[0])}</p>'
                f'<p>Identifier system: {escape(namespace)}</p>'
                f'<p>Date of birth: {birth_date}</p>'
                f'<p>Administrative gender: {gender}</p>'
                '</div>'
            )
        }
        # Construct the FHIR Patient resource
        patient = {
            "resourceType": "Patient",
            "text": narrative,
            "identifier": [
                {
                    "system": namespace,
                    "value": identifier[0],
                    "type": identifier_type
                }
            ],
            "name": [
                {
                    "family": name[0],
                    "given": [name[1]]
                }
            ],
            "birthDate": birth_date,
            "gender": gender
        }

        # Record source-to-target mapping traceability
        mappings = [
            (
                "PID-3.1",
                "Patient.identifier[0].value",
                identifier[0],
                identifier[0]
            ),
            (
                "PID-3.4",
                "Patient.identifier[0].system",
                identifier[3],
                namespace
            ),
            (
                "PID-3.5",
                "Patient.identifier[0].type",
                identifier[4],
                identifier_type
            ),
            (
                "PID-5.1",
                "Patient.name[0].family",
                name[0],
                name[0]
            ),
            (
                "PID-5.2",
                "Patient.name[0].given",
                name[1],
                [name[1]]
            ),
            (
                "PID-7",
                "Patient.birthDate",
                fields[7],
                birth_date
            ),
            (
                "PID-8",
                "Patient.gender",
                fields[8],
                gender
            )
        ]

        trace = [
            {
                "source_field": source,
                "target_element": target,
                "source_value": value,
                "target_value": output,
                "status": "mapped"
            }
            for source, target, value, output in mappings
        ]

        # Account for source metadata not mapped to Patient
        if fields[1]:
            trace.append({
                "source_field": "PID-1",
                "source_value": fields[1],
                "status": "intentionally_not_mapped",
                "reason": "Segment sequence metadata"
            })

        return {
            "status": "converted",
            "patient": patient,
            "mapping_trace": trace,
            "issues": [],
            "fhir_conformance": "not_checked"
        }

    except ValueError as error:
        return {
            "status": "rejected",
            "patient": None,
            "mapping_trace": [],
            "issues": [str(error)],
            "fhir_conformance": "not_checked"
        }


def main():

    source = (
        ROOT / "datasets" / "hl7v2" / "patient_001.hl7"
    )

    expected_path = (
        ROOT / "examples" / "patient_001_expected.json"
    )

    report_path = (
        ROOT / "reports" / "patient_001_assurance.json"
    )

    actual_path = (
        ROOT / "reports" / "patient_001_actual.json"
    )

    result = convert_pid(
        source.read_text(encoding="utf-8")
    )

    expected = json.loads(
        expected_path.read_text(encoding="utf-8")
    )

    # Compare generated and expected resources
    result["matches_expected"] = (
        result["patient"] == expected
    )

    # Save the assurance report
    report_path.write_text(
        json.dumps(result, indent=2) + "\n",
        encoding="utf-8"
    )

    # Save converted resource only when conversion succeeds
    if result["status"] == "converted":

        actual_path.write_text(
            json.dumps(result["patient"], indent=2) + "\n",
            encoding="utf-8"
        )

    else:
        # Remove stale generated output from an earlier run
        actual_path.unlink(missing_ok=True)

    print("Conversion status:", result["status"])

    print(
        "Mapped elements:",
        sum(
            row["status"] == "mapped"
            for row in result["mapping_trace"]
        )
    )

    print(
        "Matches expected output:",
        result["matches_expected"]
    )

    print(
        "FHIR conformance:",
        result["fhir_conformance"]
    )

    print("Assurance report:", report_path.name)

    return 0 if result["matches_expected"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
