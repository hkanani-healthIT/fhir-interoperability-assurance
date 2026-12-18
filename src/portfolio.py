"""Small Streamlit-facing adapter for the existing FIMAS v0.5 assurance engine."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from src.integrated_validation import assurance

ROOT = Path(__file__).resolve().parents[1]

SOURCES = {
    "adt_001": {
        "label": "ADT 001 — John Doe (synthetic)",
        "path": ROOT / "datasets/hl7v2/adt_001.hl7",
    },
    "adt_003": {
        "label": "ADT 003 — Jane Smith (synthetic)",
        "path": ROOT / "datasets/hl7v2/adt_003.hl7",
    },
}

RULESETS = {
    "default": {
        "label": "Default mapping — expected to pass semantic checks",
        "path": ROOT / "mappings/v04_rules.json",
    },
    "wrong_gender": {
        "label": "Intentional negative test — incorrect gender mapping",
        "path": ROOT / "mappings/v04_rules_wrong_gender.json",
    },
}


def run_assurance(
    source_id: str,
    ruleset_id: str,
    validator_jar: str | Path,
    *,
    java: str = "java",
    timeout: int = 180,
    allow_example_urls: bool = True,
) -> tuple[dict[str, Any], bytes | None, int]:
    """Run the existing integrated assurance function for an approved fixture.

    This adapter deliberately accepts fixture IDs, not arbitrary filesystem paths,
    and does not introduce a REST API or duplicate the transformation engine.
    """
    if source_id not in SOURCES:
        raise ValueError(f"Unsupported synthetic source ID: {source_id}")
    if ruleset_id not in RULESETS:
        raise ValueError(f"Unsupported mapping ruleset ID: {ruleset_id}")
    if not isinstance(java, str) or not java.strip():
        raise ValueError("Java executable must be provided")
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
        raise ValueError("Validator timeout must be a number")
    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("Validator timeout must be finite and positive")

    source_path = SOURCES[source_id]["path"]
    rules_path = RULESETS[ruleset_id]["path"]
    if not source_path.is_file():
        raise FileNotFoundError(f"Synthetic source fixture not found: {source_path}")
    if not rules_path.is_file():
        raise FileNotFoundError(f"Mapping configuration not found: {rules_path}")

    validator_options = {
        "jar": Path(validator_jar),
        "java": java.strip(),
        "timeout": float(timeout),
        "igs": [],
        "profiles": [],
        "tx": "n/a",
        "allow_example_urls": bool(allow_example_urls),
    }
    return assurance(source_path, rules_path, None, validator_options)


def build_download_report(
    report: dict[str, Any], source_id: str, ruleset_id: str
) -> bytes:
    """Create a useful portfolio report without local process logs or paths."""
    conformance = report.get("conformance", {})
    allowed_conformance_fields = (
        "status", "fhir_version", "igs", "profiles", "terminology",
        "timeout_seconds", "allow_example_urls", "input_sha256",
        "return_code", "issues", "counts", "reason",
    )
    safe_report = {
        "application": "FIMAS",
        "release": "1.0.0",
        "source_fixture": source_id,
        "mapping_ruleset": ruleset_id,
        "status": report.get("status"),
        "source_sha256": report.get("source_sha256"),
        "rules_sha256": report.get("rules_sha256"),
        "candidate_sha256": report.get("candidate_sha256"),
        "input_error": report.get("input_error"),
        "mapping": report.get("mapping"),
        "semantic_audit": report.get("semantic_audit"),
        "conformance": {
            key: conformance[key]
            for key in allowed_conformance_fields
            if key in conformance
        },
    }
    return (
        json.dumps(safe_report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    ).encode("utf-8")
