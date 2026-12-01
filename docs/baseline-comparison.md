# FIMAS — Existing Solution Baseline Assessment

## 1. Objective

Evaluate existing healthcare data transformation capabilities and identify potential areas for further technical exploration.

The purpose of FIMAS is not to reproduce a complete commercial integration engine. Its initial research focus is transformation transparency, mapping assurance and data integrity.

## 2. Reference Solution

Microsoft FHIR Converter

Repository: https://github.com/microsoft/FHIR-Converter

Microsoft FHIR Converter provides healthcare data transformation capabilities using configurable Liquid templates.

Documented conversion formats include HL7 V2, C-CDA, JSON and FHIR version conversion.

Its supplied HL7 V2 templates are based on HL7 V2.8.

## 3. Initial Capability Comparison

| Capability | Microsoft FHIR Converter | FIMAS v0.1 |
|---|---|---|
| HL7 V2 transformation | Documented support | Limited PID segment |
| Complete HL7 message processing | Documented support | Not implemented |
| Multiple FHIR resources | Documented support | Patient only |
| Configurable transformation templates | Supported | Not implemented |
| Identifier namespace resolution | Requires detailed assessment | Configured lookup |
| Terminology mapping | Supported through templates and configuration; details require assessment | Limited demonstration mappings |
| Field-level mapping traceability | Requires investigation | Initial implementation |
| Unsupported-input detection | Requires investigation | Limited fail-closed checks |
| Expected-output comparison | Requires investigation | Implemented for synthetic fixture |
| Automated testing | Existing project tests; comparative coverage not assessed | 13 project-specific tests |
| Independent FHIR validation | Comparative workflow requires investigation | Manual external validation |
| Regional profile support | Requires investigation | Not implemented |

## 4. Initial Findings

Established healthcare conversion engines already provide extensive transformation capabilities.

Basic HL7-to-FHIR conversion is therefore not sufficient evidence of product differentiation.

FIMAS investigates whether transparent mapping decisions, explicit unsupported-data detection and consolidated transformation assurance could improve integration workflows.

These potential advantages have not yet been established through comparative testing or customer discovery.

## 5. Proposed Executable Benchmark

A future benchmark will:

1. Select a synthetic HL7 ADT message.
2. Record the source message version and supported fields.
3. Configure comparable transformation rules.
4. Execute Microsoft FHIR Converter.
5. Execute FIMAS.
6. Normalize outputs for equivalent semantic comparison.
7. Compare preservation of identifiers, terminology and demographic information.
8. Introduce unsupported or ambiguous source information.
9. Compare error handling and reporting.
10. Independently validate generated FHIR resources.

## 6. Proposed Evaluation Metrics

- Accuracy against reviewed expected mappings.
- Preservation of source information.
- Detection of unmapped populated fields.
- Handling of unsupported inputs.
- Traceability of transformation decisions.
- FHIR conformance.
- Configuration effort.
- Reproducibility.

## 7. Limitations of This Assessment

This assessment is based on publicly available documentation.

Microsoft FHIR Converter has not yet been executed as part of this project.

The current comparison does not establish that FIMAS is more accurate, more reliable or commercially superior to existing products.

A fair benchmark requires equivalent input data, comparable configuration and clearly defined evaluation criteria.

## 8. Conclusion

The existing solution validates the relevance of healthcare interoperability technology as an established technical category.

Further development should focus on evaluating mapping assurance capabilities rather than assuming that basic conversion functionality represents an underserved market.

## 9. References

- https://github.com/microsoft/FHIR-Converter
- https://github.com/microsoft/FHIR-Converter/blob/main/docs/HL7v2-templates.md
- https://github.com/microsoft/FHIR-Converter/blob/main/docs/how-to-guides/customize-templates.md
- https://hl7.org/fhir/uv/v2mappings/
