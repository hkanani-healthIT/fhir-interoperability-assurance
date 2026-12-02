# v0.4 independent base FHIR R4 validation evidence

All data synthetic. Example URLs explicitly allowed. Manual external validation remains separate from runtime semantic checks.

- Date: Pending
- Validator CLI version: Pending (previous release used 7.0.8)
- FHIR version: 4.0.1
- Rule configuration: mappings/v04_rules.json

| Case | Bundle file | SHA-256 (from assurance report or Get-FileHash) | Errors | Warnings | Notes | Result |
|---|---|---|---|---|---|---|
| ADT 001 | reports/v04/configured_bundle.json | Pending | Pending | Pending | Pending | Pending |
| ADT 003 | reports/v04_second/configured_bundle.json | Pending | Pending | Pending | Pending | Pending |

Run from repo root:

```powershell
java -jar "D:\GitHub\tools\validator_cli.jar" "reports\v04\configured_bundle.json" -version 4.0.1 -allow-example-urls true 2>&1 | Tee-Object -FilePath "validation\v04_adt001_validator_output.txt"
java -jar "D:\GitHub\tools\validator_cli.jar" "reports\v04_second\configured_bundle.json" -version 4.0.1 -allow-example-urls true 2>&1 | Tee-Object -FilePath "validation\v04_adt003_validator_output.txt"
```

Record actual results, warnings and corrective actions. Review logs for sensitive details; keep original logs outside the repository if redacting. Revalidate if generated output changes. A semantic check pass is not external FHIR conformance. No regional profiles have been evaluated.
