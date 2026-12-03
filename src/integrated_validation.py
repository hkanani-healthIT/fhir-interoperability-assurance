"""Map or audit an ADT Bundle and require HL7 FHIR validation before acceptance."""
import argparse
import hashlib
import json
import math
from pathlib import Path

from src.fhir_validator import validate
from src.mapping_engine import DEFAULT_RULES, ROOT, convert_configured, strict_json
from src.semantic_audit import audit_bundle


def serialize(data):
    return (json.dumps(data, indent=2, allow_nan=False) + "\n").encode("utf-8")


def assurance(source_path, rules_path, candidate_path, validator_options):
    report = {"status": "rejected", "semantic_audit": {"status": "not_checked"},
              "conformance": {"status": "not_checked"}}
    payload = None
    try:
        raw = source_path.read_bytes()
        source = raw.decode("utf-8")
        other = (candidate_path or rules_path).read_bytes()
        data = strict_json(other.decode("utf-8"))
        report["source_sha256"] = hashlib.sha256(raw).hexdigest()
        if candidate_path:
            if not isinstance(data, dict) or data.get("resourceType") != "Bundle":
                raise ValueError("Candidate must be a FHIR Bundle JSON object")
            serialize(data)  # Reject non-finite JSON numbers before writing evidence.
            try:
                report["semantic_audit"] = audit_bundle(source, data)
            except (AttributeError, IndexError, KeyError, TypeError) as exc:
                raise ValueError("Candidate has an invalid structure for semantic audit") from exc
            payload = other
        else:
            mapping = convert_configured(source, data)
            bundle = mapping.pop("bundle")
            report["semantic_audit"] = mapping.pop("semantic_audit")
            report["mapping"] = mapping
            report["rules_sha256"] = hashlib.sha256(other).hexdigest()
            if bundle is not None:
                payload = serialize(bundle)
    except (OSError, ValueError, RecursionError) as exc:
        report["input_error"] = str(exc)
        return report, None, 2

    if payload is not None:
        report["candidate_sha256"] = hashlib.sha256(payload).hexdigest()
    if report["semantic_audit"]["status"] != "passed":
        return report, None, 1
    report["conformance"] = validate(payload, **validator_options)
    status = report["conformance"]["status"]
    if status == "passed":
        report["status"] = "accepted"
        return report, None if candidate_path else payload, 0
    return report, None, 1 if status == "failed" else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path,
                        default=ROOT / "datasets/hl7v2/adt_001.hl7")
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--rules", type=Path, default=DEFAULT_RULES)
    inputs.add_argument("--candidate", type=Path)
    parser.add_argument("--jar", type=Path, required=True)
    parser.add_argument("--java", default="java")
    parser.add_argument("--timeout", type=float, default=180)
    parser.add_argument("--ig", action="append", default=[])
    parser.add_argument("--profile", action="append", default=[])
    parser.add_argument("--tx", default="n/a")
    parser.add_argument("--allow-example-urls", action="store_true",
                        help="Permit example.org identifier namespaces in synthetic runs")
    parser.add_argument("--out-dir", type=Path, required=True,
                        help="A new directory dedicated to this run")
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be finite and positive")
    try:
        args.out_dir.mkdir(parents=True, exist_ok=False)
        report, bundle, code = assurance(
            args.source, args.rules, args.candidate,
            dict(jar=args.jar, java=args.java, timeout=args.timeout, igs=args.ig,
                 profiles=args.profile, tx=args.tx, allow_example_urls=args.allow_example_urls),
        )
        # Publish the report last so it acts as the completion marker.
        if bundle is not None:
            bundle_tmp = args.out_dir / "bundle.tmp"
            bundle_tmp.write_bytes(bundle)
        report_tmp = args.out_dir / "assurance.tmp"
        report_tmp.write_bytes(serialize(report))
        if bundle is not None:
            bundle_tmp.replace(args.out_dir / "validated_bundle.json")
        report_tmp.replace(args.out_dir / "assurance.json")
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Run could not be completed: {exc}\n")
    print(f"{report['status']} | semantic {report['semantic_audit']['status']} | "
          f"FHIR {report['conformance']['status']} | {args.out_dir / 'assurance.json'}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
