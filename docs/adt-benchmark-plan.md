# ADT A01 baseline experiment

## Status
Planned; no external converter results have been obtained. Microsoft FHIR Converter supports ADT_A01 templates and produces resources beyond the Patient. Supplied templates are based on V2.8, so comparing the default templates against this V2.5.1 demonstration requires caution.

## Method
1. Use the same synthetic ADT 001 input, record its SHA-256, and identify the external converter version, template version and configuration. Use a separate external tools directory.
2. Run a supported official Microsoft converter implementation with root template ADT_A01. Preserve the output and logs locally. Record errors, warnings and blockers. Do not disable Windows security or provision paid cloud services simply to complete this milestone.
3. Extract the Patient from the output (it may be nested in a Bundle), and compare semantic values rather than raw JSON. Compare identifier value, system and type, family/given name, birth date and administrative gender. Document namespace configuration differences. Do not count equivalent representations as defects.
4. Record other resources (Encounter, MessageHeader, etc.), mapping visibility, and handling of the populated source fields. Do not claim an absence of assurance capabilities without investigating the configuration and documentation.
5. Independently validate each comparable Patient using the same validator settings. Note that validation of a standalone Patient is not equivalent to validation of a complete message Bundle.
6. Repeat with the invalid version fixture as a local-profile behaviour experiment. A converter may legitimately support that version; do not classify conversion as an error merely because FIMAS rejects it.

| Measure | FIMAS | Microsoft | Evidence / notes |
|---|---|---|---|
| Version / configuration | Pending | Pending | |
| Patient output | Pending | Pending | |
| Identifier value and namespace | Pending | Pending | |
| Name / date / gender | Pending | Pending | |
| Other resources | Pending | Pending | |
| Deferred fields / traceability | Pending | Pending | |
| Validator findings | Pending | Pending | |
| Invalid-version behaviour | Pending | Pending | |

## References
- https://github.com/microsoft/FHIR-Converter
- https://github.com/microsoft/FHIR-Converter/blob/main/docs/HL7v2-templates.md
- https://github.com/microsoft/FHIR-Converter/blob/main/docs/how-to-guides/use-convert-web-apis.md
