# FIMAS — Technical Design Document

## Document Control

| Attribute | Details |
|---|---|
| Project | FHIR Interoperability & Mapping Assurance Studio |
| Initiative | HIL-001A |
| Version | 0.1.0 |
| Date | December 1, 2026 |
| Status | Initial functional proof of concept |
| Source standard | HL7 V2.5.1 subset |
| Target standard | HL7 FHIR R4 (4.0.1) |

## 1. Background and Problem Statement

Healthcare organizations operate information systems using different healthcare data exchange standards. Transforming information between legacy HL7 V2 systems and modern FHIR-based applications introduces challenges involving data completeness, terminology consistency, identifier resolution, semantic accuracy and conformance.

A structurally valid FHIR resource does not necessarily establish that the original source information has been accurately preserved.

FIMAS explores an approach that combines deterministic healthcare data transformation with mapping assurance and independent standards-based validation.

## 2. Project Objectives

- Demonstrate legacy healthcare data transformation into FHIR.
- Establish transparent source-to-target mapping specifications.
- Preserve supported source information.
- Detect unsupported or incomplete input.
- Generate actionable transformation assurance reports.
- Independently validate generated FHIR resources.
- Establish a reproducible testing framework.

## 3. Current Implementation Scope

Version 0.1 supports:

- A single synthetic HL7 V2 PID segment.
- One medical record identifier.
- A configured assigning authority.
- One family name and given name.
- Complete dates of birth in YYYYMMDD format.
- Selected administrative sex terminology codes.
- FHIR R4 Patient resource generation.
- Dynamic XHTML narrative generation.
- Field-level mapping traceability.
- Unsupported-input rejection.
- Expected-output comparison.
- Automated testing.
- Manual independent FHIR R4 validation.

## 4. System Architecture

The current application follows this processing sequence:

1. Read synthetic HL7 source data.
2. Parse fields and components.
3. Check supported input scope.
4. Resolve identifiers and terminology.
5. Transform demographic values.
6. Generate the FHIR Patient resource.
7. Generate a human-readable XHTML narrative.
8. Produce a mapping assurance report.
9. Compare actual and expected resources.
10. Execute automated regression tests.
11. Independently validate the generated resource.

The Python transformation engine and the external FHIR Validator currently operate independently.

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12.10 | Transformation and assurance logic |
| HL7 V2.5.1 | Assumed source standard |
| FHIR R4 | Target resource model |
| JSON | Structured resource and report format |
| CSV | Mapping specification |
| pytest | Automated testing |
| Java | FHIR Validator runtime |
| HL7 FHIR Validator CLI | Independent conformance validation |
| VS Code | Development environment |
| Git and GitHub | Version control and documentation |

## 6. Data Mapping Strategy

| Source field | Target FHIR element | Transformation |
|---|---|---|
| PID-3.1 | Patient.identifier.value | Direct mapping |
| PID-3.4 | Patient.identifier.system | Configured namespace lookup |
| PID-3.5 | Patient.identifier.type | Terminology and structure mapping |
| PID-5.1 | Patient.name.family | Direct mapping |
| PID-5.2 | Patient.name.given | Array transformation |
| PID-7 | Patient.birthDate | Date formatting |
| PID-8 | Patient.gender | Terminology mapping |

PID-1 is recorded as segment sequence metadata and is intentionally not mapped to the Patient resource.

## 7. Key Architectural Decisions

### 7.1 Deterministic Transformation

Healthcare data is transformed using explicit programmed rules rather than generative AI.

This approach supports reproducibility, traceability and predictable behaviour.

### 7.2 Identifier Namespace Resolution

The fictional assigning authority DEMO is mapped to a configured example URI.

Unknown assigning authorities are rejected rather than assigned an invented identifier namespace.

### 7.3 Fail-Closed Input Handling

Unsupported populated fields, invalid dates, unsupported terminology and unsupported HL7 structures cause conversion rejection.

This reduces the risk of silently discarding information.

### 7.4 Mapping Traceability

Successful conversions record the original source field, source value, target element, transformed value and mapping status.

### 7.5 Human-Readable Narrative

The Patient resource includes an automatically generated XHTML narrative.

Python HTML escaping is used when inserting source-derived text into the narrative.

### 7.6 Independent Validation

FHIR conformance validation is performed separately from transformation testing using the official HL7 FHIR Validator.

A successful expected-output comparison does not automatically imply FHIR conformance.

## 8. Testing and Validation

The initial automated test suite contains 13 test cases covering expected resource generation, mapping traceability, terminology conversion and unsupported-input rejection.

Independent base FHIR R4 validation of the first synthetic Patient resource produced:

- Errors: 0
- Warnings: 0
- Informational notes: 1
- Informational message: All OK

Example URLs were explicitly permitted for the synthetic-data experiment.

Detailed findings and validation evidence are maintained in the validation directory.

## 9. Known Limitations

- The implementation is not a complete HL7 V2 message parser.
- The source version is assumed rather than extracted from an MSH segment.
- Repeated identifiers and names are unsupported.
- Partial birth dates are unsupported.
- Only selected terminology codes are supported.
- The CSV mapping specification is documentation rather than executable configuration.
- Rejected inputs currently report the first detected issue.
- Mapping traces are generated by the transformation engine and are not independent evidence of semantic accuracy.
- The FHIR Validator is not integrated into the Python application.
- Canadian and other regional FHIR profiles have not been evaluated.
- Production security, patient identity matching and live healthcare integration are outside the current scope.

## 10. Privacy and Clinical Safety

All project datasets are synthetic.

The prototype must not process real patient information, confidential employer information or production healthcare records.

This project is intended for educational, research and professional portfolio demonstration purposes.

## 11. Development Methodology

Development follows incremental feature implementation, explicit mapping specification, expected-output testing, defect investigation, regression testing and independent standards validation.

AI-assisted development is used to support code drafting and technical exploration. The project author is responsible for reviewing implementation decisions, executing tests and documenting verified results.

## 12. Future Development

- Complete HL7 ADT message ingestion.
- Message header and version identification.
- Multiple segment processing.
- Patient and Encounter resource generation.
- Resource references and FHIR Bundles.
- Configurable mapping rules.
- Enhanced mapping assurance.
- Integrated FHIR validation.
- Regional implementation guide validation.
- Backend API development.
- Interactive web-based interface.

## 13. References

- https://hl7.org/fhir/R4/
- https://hl7.org/fhir/R4/patient.html
- https://hl7.org/fhir/uv/v2mappings/
- https://github.com/hapifhir/org.hl7.fhir.core
- https://github.com/microsoft/FHIR-Converter
