"""Simulated validator process and integrated publishing tests."""
import hashlib
import json
from pathlib import Path
import subprocess

import pytest

from src import fhir_validator, integrated_validation

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "datasets/hl7v2/adt_001.hl7"
PAYLOAD = b'{"resourceType":"Patient"}'


def outcome(*severities):
    return {"resourceType": "OperationOutcome", "issue": [
        {"severity": severity, "code": "processing", "details": {"text": severity},
         "expression": ["Bundle.entry[0]"]} for severity in severities
    ]}


@pytest.fixture
def simulator(monkeypatch, tmp_path):
    jar = tmp_path / "validator jar.jar"
    jar.touch()
    calls = []

    def install(document=None, code=0, *, timeout=False):
        monkeypatch.setattr(fhir_validator.shutil, "which", lambda java: java)

        def run(command, **options):
            calls.append((command, options, Path(command[3]).read_bytes()))
            if timeout:
                raise subprocess.TimeoutExpired(command, options["timeout"])
            target = Path(command[command.index("-output") + 1])
            if document is not None:
                target.write_text(document if isinstance(document, str) else
                                  json.dumps(document), encoding="utf-8")
            return subprocess.CompletedProcess(command, code, b"validator stdout", b"")

        monkeypatch.setattr(fhir_validator.subprocess, "run", run)
        return jar, calls

    return install


@pytest.mark.parametrize("document,code,status", [
    (outcome(), 0, "passed"),
    ({"resourceType": "OperationOutcome"}, 0, "passed"),
    (outcome("warning", "information"), 0, "passed"),
    (outcome("error"), 0, "failed"),
    (outcome("fatal"), 1, "failed"),
    (outcome("warning"), 1, "unavailable"),
    (outcome("error"), 1, "failed"),
    ({"resourceType": "Bundle", "type": "collection",
      "entry": [{"resource": outcome("error")}]}, 0, "failed"),
    ({"resourceType": "Bundle", "entry": []}, 0, "unavailable"),
    ({"resourceType": "Patient"}, 0, "unavailable"),
    (outcome("unknown"), 0, "unavailable"),
    ({"resourceType": "OperationOutcome", "issue": [{"severity": "warning"}]}, 0, "unavailable"),
    ('{"resourceType":"OperationOutcome","issue":[],"issue":[]}', 0, "unavailable"),
    ("<OperationOutcome/>", 0, "unavailable"),
    (None, 0, "unavailable"),
    (None, 7, "unavailable"),
])
def test_validator_result(simulator, document, code, status):
    jar, _ = simulator(document, code)
    result = fhir_validator.validate(PAYLOAD, jar)
    assert result["status"] == status
    assert result["return_code"] == code
    assert sum(result["counts"].values()) == len(result["issues"])


def test_command_and_isolation(simulator):
    jar, calls = simulator(outcome("warning", "information", "information"))
    result = fhir_validator.validate(
        PAYLOAD, jar, java="Java with spaces", timeout=9, igs=["a#1", "b#2"],
        profiles=["https://example.org/Profile"], allow_example_urls=True,
    )
    command, options, payload = calls[0]
    assert command[:3] == ["Java with spaces", "-jar", str(jar)]
    assert command[4:8] == ["-version", "4.0.1", "-tx", "n/a"]
    assert command[10:] == ["-output-style", "json", "-allow-example-urls",
                            "-ig", "a#1", "-ig", "b#2", "-profile", "https://example.org/Profile"]
    assert options == {"timeout": 9, "capture_output": True, "check": False}
    assert not Path(command[3]).exists()
    assert payload == PAYLOAD
    assert result["counts"] == {"warning": 1, "information": 2, "error": 0, "fatal": 0}
    assert result["issues"][0]["expression"] == ["Bundle.entry[0]"]


def test_timeout(simulator):
    jar, _ = simulator(timeout=True)
    result = fhir_validator.validate(PAYLOAD, jar, timeout=1)
    assert result["status"] == "unavailable"
    assert "exceeded" in result["reason"]


def test_missing_dependencies(simulator, monkeypatch):
    jar, calls = simulator()
    assert fhir_validator.validate(PAYLOAD, jar.with_suffix(".missing"))["status"] == "unavailable"
    monkeypatch.setattr(fhir_validator.shutil, "which", lambda java: None)
    assert fhir_validator.validate(PAYLOAD, jar)["status"] == "unavailable"
    assert not calls


@pytest.mark.parametrize("document,wrong_rules,expected", [
    (outcome("warning"), False, 0),
    (outcome("error"), False, 1),
    (None, False, 2),
    (outcome(), True, 1),
])
def test_integrated_cli(simulator, monkeypatch, tmp_path, document, wrong_rules, expected):
    jar, calls = simulator(document)
    folder = tmp_path / "new report folder"
    argv = ["integrated_validation", str(SOURCE), "--jar", str(jar), "--out-dir", str(folder)]
    if wrong_rules:
        argv.extend(("--rules", str(ROOT / "mappings/v04_rules_wrong_gender.json")))
    monkeypatch.setattr("sys.argv", argv)
    assert integrated_validation.main() == expected
    report = json.loads((folder / "assurance.json").read_bytes())
    output = folder / "validated_bundle.json"
    assert output.exists() == (expected == 0)
    assert (report["status"] == "accepted") == (expected == 0)
    assert len(report["semantic_audit"]["checks"]) == 31
    assert bool(calls) != wrong_rules
    if wrong_rules:
        assert report["conformance"]["status"] == "not_checked"
    if expected == 0:
        assert output.read_bytes() == calls[0][2]
        assert report["candidate_sha256"] == hashlib.sha256(output.read_bytes()).hexdigest()
        with pytest.raises(SystemExit) as rerun:
            integrated_validation.main()
        assert rerun.value.code == 2
        assert output.read_bytes() == calls[0][2]


def test_existing_candidate_is_read_only(simulator, tmp_path):
    jar, calls = simulator(outcome("information"))
    options = {"jar": jar}
    _, payload, _ = integrated_validation.assurance(
        SOURCE, integrated_validation.DEFAULT_RULES, None, options)
    candidate = tmp_path / "existing.json"
    candidate.write_bytes(payload + b" ")
    report, published, code = integrated_validation.assurance(
        SOURCE, integrated_validation.DEFAULT_RULES, candidate, options)
    assert code == 0
    assert report["status"] == "accepted"
    assert published is None
    assert candidate.read_bytes() == calls[-1][2] == payload + b" "


def test_invalid_candidate_skips_java(simulator, tmp_path):
    jar, calls = simulator(outcome())
    candidate = tmp_path / "existing.json"
    candidate.write_text("[]", encoding="utf-8")
    report, published, code = integrated_validation.assurance(
        SOURCE, integrated_validation.DEFAULT_RULES, candidate, {"jar": jar})
    assert code == 2
    assert report["conformance"]["status"] == "not_checked"
    assert published is None
    assert not calls
