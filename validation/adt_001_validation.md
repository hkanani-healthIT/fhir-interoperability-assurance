# ADT 001 — Patient resource validation

Status: pending local execution. Do not replace pending values without evidence.

- Input: datasets/hl7v2/adt_001.hl7
- Output: reports/adt_001_patient.json
- Target: base FHIR R4 (4.0.1)
- Validator CLI release: Pending (verify installed version)
- Date: Pending
- Example URLs: explicitly permitted for synthetic testing

```powershell
java -jar "D:\GitHub\tools\validator_cli.jar" "reports\adt_001_patient.json" -version 4.0.1 -allow-example-urls true
```

| Metric | Observed result |
|---|---|
| Exit code | Pending |
| Errors | Pending |
| Warnings | Pending |
| Notes | Pending |
| Findings / corrective actions | Pending |

The Patient output should equal the v0.1 expected resource. Validation of this Patient does not validate the original ADT message or any unimplemented FHIR resources. The assurance report's `fhir_conformance` remains `not_checked` because the validator is run separately.
