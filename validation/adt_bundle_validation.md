# FIMAS v0.3 — Independent Bundle validation

## Environment
- Validator release: record actual version (previously 7.0.8)
- FHIR target: R4 (4.0.1)
- Scope: Base FHIR, collection Bundle, synthetic example URLs permitted
- Date: pending

## Commands (PowerShell, repository root)

```powershell
java -jar "D:\GitHub\tools\validator_cli.jar" "reports\adt_bundle.json" -version 4.0.1 -allow-example-urls true
java -jar "D:\GitHub\tools\validator_cli.jar" "reports\v03_second\adt_bundle.json" -version 4.0.1 -allow-example-urls true
```

## Actual results

| Metric | adt_001 Bundle | adt_003 Bundle |
|---|---|---|
| Errors | Target: 0 | Target: 0 |
| Warnings | Not recorded | Not recorded |
| Notes | Not recorded | Not recorded |
| Validator exit code | Not recorded | Not recorded |
| Outcome | Not recorded | Not recorded |

Record findings and remediation here. Review saved validator logs for sensitive local information; sanitize paths if necessary without changing findings. Preserve originals outside the repository if redacted. If rerun after a change, record the new result.

Local automated tests and reference checks are not independent FHIR validation. Only synthetic base-R4 resources are in scope. No regional profile or FHIR messaging conformance is claimed. Generated reports remain not_checked until validator integration is implemented.
