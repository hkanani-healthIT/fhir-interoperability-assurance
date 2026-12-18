"""Tests for the thin Streamlit adapter; the v0.5 engine remains separately tested."""
import json
from pathlib import Path

import pytest

from src import portfolio


def test_run_assurance_reuses_existing_engine(monkeypatch):
    captured = {}
    expected = (
        {"status": "accepted", "semantic_audit": {"status": "passed"},
         "conformance": {"status": "passed"}},
        b'{"resourceType":"Bundle"}',
        0,
    )

    def fake_assurance(source, rules, candidate, options):
        captured.update(source=source, rules=rules, candidate=candidate, options=options)
        return expected

    monkeypatch.setattr(portfolio, "assurance", fake_assurance)
    report, payload, code = portfolio.run_assurance(
        "adt_001", "default", r"D:\tools\validator_cli.jar",
        java="java.exe", timeout=90, allow_example_urls=True,
    )
    assert (report, payload, code) == expected
    assert captured["source"] == portfolio.SOURCES["adt_001"]["path"]
    assert captured["rules"] == portfolio.RULESETS["default"]["path"]
    assert captured["candidate"] is None
    assert captured["options"] == {
        "jar": Path(r"D:\tools\validator_cli.jar"), "java": "java.exe",
        "timeout": 90.0, "igs": [], "profiles": [], "tx": "n/a",
        "allow_example_urls": True,
    }


def test_rejects_unknown_source_before_engine(monkeypatch):
    monkeypatch.setattr(portfolio, "assurance", lambda *a, **k: pytest.fail("must not run"))
    with pytest.raises(ValueError, match="Unsupported synthetic source"):
        portfolio.run_assurance("unknown", "default", "validator.jar")


def test_rejects_unknown_ruleset_before_engine(monkeypatch):
    monkeypatch.setattr(portfolio, "assurance", lambda *a, **k: pytest.fail("must not run"))
    with pytest.raises(ValueError, match="Unsupported mapping ruleset"):
        portfolio.run_assurance("adt_001", "unknown", "validator.jar")


@pytest.mark.parametrize("timeout", [0, -1, float("inf"), float("nan"), True, "180"])
def test_rejects_invalid_timeout(timeout):
    with pytest.raises(ValueError, match="timeout"):
        portfolio.run_assurance("adt_001", "default", "validator.jar", timeout=timeout)


def test_download_report_preserves_findings_and_omits_process_logs():
    report = {
        "status": "accepted",
        "source_sha256": "source-hash",
        "rules_sha256": "rules-hash",
        "candidate_sha256": "candidate-hash",
        "mapping": {"rule_trace": [{"rule_id": "P01"}]},
        "semantic_audit": {
            "status": "passed",
            "checks": [{"check": "example", "status": "passed"}],
        },
        "conformance": {
            "status": "passed",
            "fhir_version": "4.0.1",
            "counts": {"warning": 1},
            "issues": [{"severity": "warning", "code": "example"}],
            "stdout_tail": "local stdout path",
            "stderr_tail": "local stderr path",
            "outcome": {"resourceType": "OperationOutcome"},
        },
    }
    result = json.loads(portfolio.build_download_report(report, "adt_001", "default"))
    assert result["release"] == "1.0.0"
    assert result["source_sha256"] == "source-hash"
    assert result["semantic_audit"]["status"] == "passed"
    assert result["conformance"]["issues"][0]["severity"] == "warning"
    assert "stdout_tail" not in result["conformance"]
    assert "stderr_tail" not in result["conformance"]
    assert "outcome" not in result["conformance"]


def test_download_report_is_valid_utf8_json():
    data = portfolio.build_download_report(
        {"status": "rejected", "semantic_audit": {}, "conformance": {}},
        "adt_003", "wrong_gender",
    )
    assert data.endswith(b"\n")
    assert json.loads(data.decode("utf-8"))["mapping_ruleset"] == "wrong_gender"
