"""Restricted synthetic ADT A01 ingestion. Not a general HL7 validator."""
import argparse
import json
import re
from datetime import datetime
from pathlib import Path

from src.hl7_parser import convert_pid

ROOT = Path(__file__).resolve().parent.parent
ORDER = ("MSH", "EVN", "PID", "PV1")
ALLOWED = {
    "MSH": {1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12},
    "EVN": {1, 2},
    "PV1": {1, 2, 3, 19},
}


class ProfileError(ValueError):
    def __init__(self, location, message):
        self.location = location
        super().__init__(message)


def require(condition, location, message):
    if not condition:
        raise ProfileError(location, message)


def field(fields, n):
    return fields[n] if n < len(fields) else ""


def token(value, location):
    require(re.fullmatch(r"[A-Za-z0-9_.-]+", value), location,
            "Expected a nonempty simple demonstration token")
    return value


def timestamp(value, location):
    require(re.fullmatch(r"[0-9]{14}", value), location,
            "Expected YYYYMMDDHHMMSS without timezone")
    try:
        datetime.strptime(value, "%Y%m%d%H%M%S")
    except ValueError:
        raise ProfileError(location, "Invalid calendar date or time") from None
    return value  # preserve source precision; never invent timezone


def check_fields(segment, fields):
    for n, value in enumerate(fields[1:], 1):
        if value and n not in ALLOWED[segment]:
            raise ProfileError(f"{segment}-{n}", "Populated field outside demo profile")


def parse_message(text):
    require(isinstance(text, str) and bool(text), "message", "Empty or non-text message")
    require(all(c in "\r\n" or 32 <= ord(c) <= 126 for c in text),
            "message", "Only printable ASCII and line endings supported")
    # Accept wire-style CR and editor-friendly LF/CRLF, not MLLP framing.
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if normalized.endswith("\n"):
        normalized = normalized[:-1]
    lines = normalized.split("\n")
    require(all(lines), "message", "Empty segment or message")
    require(lines[0].startswith("MSH|"), "MSH-1", "Expected MSH and pipe field separator")
    names = tuple(line[:3] for line in lines)
    require(names == ORDER, "message", "Expected exactly MSH, EVN, PID, PV1 in order")
    require(all(line[3:4] == "|" for line in lines), "message", "Malformed segment separator")
    # MSH-1 is the separator itself, not the first split value.
    msh = ["MSH", "|"] + lines[0].split("|")[1:]
    evn = lines[1].split("|")
    pid = lines[2]
    pv1 = lines[3].split("|")
    for name, values in (("MSH", msh), ("EVN", evn), ("PV1", pv1)):
        check_fields(name, values)
    require(field(msh, 2) == r"^~\&", "MSH-2", "Unsupported encoding characters")
    require(field(msh, 9) == "ADT^A01^ADT_A01", "MSH-9", "Only ADT A01 supported")
    require(field(msh, 11) == "T", "MSH-11", "Only training/test processing ID T supported")
    require(field(msh, 12) == "2.5.1", "MSH-12", "Only HL7 V2.5.1 supported")
    metadata = {
        "sending_application": token(field(msh, 3), "MSH-3"),
        "sending_facility": token(field(msh, 4), "MSH-4"),
        "receiving_application": token(field(msh, 5), "MSH-5"),
        "receiving_facility": token(field(msh, 6), "MSH-6"),
        "message_datetime_raw": timestamp(field(msh, 7), "MSH-7"),
        "message_type": "ADT", "trigger_event": "A01", "message_structure": "ADT_A01",
        "control_id": token(field(msh, 10), "MSH-10"),
        "processing_id": "T", "version": "2.5.1",
    }
    require(field(evn, 1) == "A01", "EVN-1", "Event does not match MSH-9")
    event = {"event_type": "A01", "recorded_datetime_raw": timestamp(field(evn, 2), "EVN-2")}
    require(field(pv1, 1) == "1", "PV1-1", "Expected demo visit set ID 1")
    require(field(pv1, 2) == "I", "PV1-2", "Only inpatient class I supported")
    location = field(pv1, 3).split("^")
    require(len(location) == 3, "PV1-3", "Expected point of care, room, bed")
    for item in location:
        token(item, "PV1-3")
    visit_id = field(pv1, 19).split("^")
    require(len(visit_id) == 5 and visit_id[1:] == ["", "", "DEMO", "VN"],
            "PV1-19", "Expected one demo visit identifier")
    visit = {"set_id": "1", "patient_class": "I", "point_of_care": location[0],
             "room": location[1], "bed": location[2],
             "visit_id": token(visit_id[0], "PV1-19.1"),
             "assigning_authority": "DEMO", "identifier_type": "VN"}
    # PID-1 has no direct Patient target; enforce the local profile set ID.
    require(field(pid.split("|"), 1) == "1", "PID-1", "Expected demo PID set ID 1")
    patient_result = convert_pid(pid)
    if patient_result["status"] != "converted":
        raise ProfileError("PID", "; ".join(patient_result["issues"]))
    accounting = []
    for name, values in (("MSH", msh), ("EVN", evn), ("PV1", pv1)):
        for n, value in enumerate(values[1:], 1):
            if value:
                status = ("syntax_used" if name == "MSH" and n in (1, 2)
                          else "intentionally_not_mapped" if name == "PV1" and n == 1
                          else "retained_metadata" if name == "MSH"
                          else "deferred_fhir_mapping")
                accounting.append({"source_field": f"{name}-{n}", "source_value": value, "status": status})
    accounting.extend(patient_result["mapping_trace"])
    return {"status": "partial", "message_metadata": metadata, "event": event,
            "visit": visit, "patient": patient_result["patient"],
            "field_accounting": accounting, "issues": [],
            "limitations": ["Only Patient generated; EVN and PV1 FHIR mappings deferred",
                            "MSH metadata retained in report; no MessageHeader or Bundle generated",
                            "Local demo profile checks only; not full HL7 V2 conformance"],
            "fhir_conformance": "not_checked"}


def convert_adt(text):
    try:
        return parse_message(text)
    except ProfileError as exc:
        return {"status": "rejected", "message_metadata": None, "event": None,
                "visit": None, "patient": None, "field_accounting": [],
                "issues": [{"location": exc.location, "message": str(exc)}],
                "limitations": ["First detected issue only; no output generated"],
                "fhir_conformance": "not_checked"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path,
                        default=ROOT / "datasets/hl7v2/adt_001.hl7")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "reports")
    args = parser.parse_args()
    # Explicit byte decoding preserves input segment delimiters.
    try:
        text = args.source.read_bytes().decode("utf-8")
    except (OSError, UnicodeError) as exc:
        parser.exit(2, f"Input read failed: {exc}\n")
    result = convert_adt(text)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    # Separate output directory recommended for each experiment.
    report = args.out_dir / "adt_001_assurance.json"
    patient = args.out_dir / "adt_001_patient.json"
    report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if result["patient"] is not None:
        patient.write_text(json.dumps(result["patient"], indent=2) + "\n", encoding="utf-8")
    else:
        patient.unlink(missing_ok=True)
    print("Message status:", result["status"])
    print("Patient generated:", result["patient"] is not None)
    print("Mapped Patient elements:", sum(x["status"] == "mapped" for x in result["field_accounting"]))
    print("Deferred FHIR mappings:", sum(x["status"] == "deferred_fhir_mapping" for x in result["field_accounting"]))
    print("Issues:", len(result["issues"]))
    print("FHIR conformance:", result["fhir_conformance"])
    print("Assurance report:", report.name)
    for issue in result["issues"]:
        print(f"{issue['location']}: {issue['message']}")
    return 0 if result["status"] == "partial" else 1


if __name__ == "__main__":
    raise SystemExit(main())
