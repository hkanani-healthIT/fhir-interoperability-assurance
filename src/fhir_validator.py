"""Run the HL7 Java validator for one FHIR JSON resource."""
import hashlib
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from src.mapping_engine import strict_json

SEVERITIES = ("fatal", "error", "warning", "information")


def findings(document):
    """Normalize standalone outcomes or a collection of outcomes."""
    if not isinstance(document, dict):
        raise ValueError("Expected a FHIR JSON object")
    outcomes = [document]
    if document.get("resourceType") == "Bundle":
        entries = document.get("entry")
        if not isinstance(entries, list) or len(entries) != 1:
            raise ValueError("Expected exactly one outcome for the single input")
        outcomes = [entry.get("resource") if isinstance(entry, dict) else None
                    for entry in entries]
    normalized = []
    for outcome in outcomes:
        if not isinstance(outcome, dict) or outcome.get("resourceType") != "OperationOutcome":
            raise ValueError("Expected OperationOutcome")
        # HL7 can serialize a clean outcome without an issue property.
        issues = outcome.get("issue", [])
        if not isinstance(issues, list):
            raise ValueError("Invalid OperationOutcome.issue")
        for issue in issues:
            if (not isinstance(issue, dict) or issue.get("severity") not in SEVERITIES
                    or not isinstance(issue.get("code"), str) or not issue["code"]):
                raise ValueError("Invalid issue severity or code")
            normalized.append({key: issue[key] for key in
                               ("severity", "code", "details", "diagnostics", "expression", "location")
                               if key in issue})
    return normalized


def validate(payload, jar, *, java="java", timeout=180, igs=(), profiles=(), tx="n/a",
             allow_example_urls=False):
    result = {
        "status": "unavailable", "fhir_version": "4.0.1", "igs": list(igs),
        "profiles": list(profiles), "terminology": tx, "timeout_seconds": timeout,
        "allow_example_urls": allow_example_urls,
        "input_sha256": hashlib.sha256(payload).hexdigest(),
        "return_code": None, "issues": [], "counts": dict.fromkeys(SEVERITIES, 0),
    }
    try:
        executable = shutil.which(java)
        if not executable:
            raise FileNotFoundError(f"Java executable not found: {java}")
        jar = Path(jar).resolve(strict=True)
        if not jar.is_file():
            raise ValueError("Validator JAR must be a file")
        with TemporaryDirectory(prefix="fimas-validator-") as folder:
            source = Path(folder) / "candidate.json"
            output = Path(folder) / "outcome.json"
            source.write_bytes(payload)
            command = [executable, "-jar", str(jar), str(source), "-version", "4.0.1",
                       "-tx", tx, "-output", str(output), "-output-style", "json"]
            if allow_example_urls:
                command.append("-allow-example-urls")
            for flag, values in (("-ig", result["igs"]), ("-profile", result["profiles"])):
                for value in values:
                    command.extend((flag, value))
            run = subprocess.run(command, capture_output=True, timeout=timeout, check=False)
            result["return_code"] = run.returncode
            for name in ("stdout", "stderr"):
                raw = getattr(run, name)
                result[name + "_tail"] = raw[-4000:].decode("utf-8", errors="replace")
            outcome = strict_json(output.read_text(encoding="utf-8-sig"))
            result["issues"] = findings(outcome)
            result["outcome"] = outcome
    except subprocess.TimeoutExpired:
        result["reason"] = f"Validator exceeded {timeout} seconds"
        return result
    except (OSError, ValueError, RecursionError) as exc:
        result["reason"] = str(exc)
        return result

    for issue in result["issues"]:
        result["counts"][issue["severity"]] += 1
    if result["counts"]["fatal"] or result["counts"]["error"]:
        result["status"] = "failed"
    elif result["return_code"]:
        result["reason"] = "Validator exited nonzero without a fatal or error finding"
    else:
        result["status"] = "passed"
    return result
