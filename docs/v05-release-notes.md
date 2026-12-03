# FIMAS v0.5.0 — Integrated FHIR Conformance Validation

Development pre-release for HIL-001A.

## What changed

- Added `python -m src.integrated_validation` for source-to-Bundle conversion and audit of an existing FHIR Bundle.
- Combined source-aware semantic assurance with HL7 FHIR R4 OperationOutcome findings in one report.
- Withheld converted Bundle output on semantic rejection, fatal or error findings, missing validator dependencies, timeout and invalid validator responses.
- Added configurable Java, validator JAR, terminology, timeout, implementation guide and profile options. Added an explicit synthetic example-URL setting.
- Added a Windows guide, reproducible test commands and Canadian profile evaluation instructions.

## Verification

The v0.4 baseline passed 105 tests. The integrated suite passed 130 tests, including 25 simulated cases. Real HL7 validator 7.0.8 tests used Java 21 and cached R4 packages with remote terminology disabled. The strict runs rejected both Bundles with two example-domain namespace errors each. The synthetic setting admitted both Bundles with one Encounter identifier-type warning each. See the validation evidence for run settings and remaining profile work.

## Scope

The converter covers the same restricted synthetic ADT scope and emits an R4 collection Bundle. Warnings remain visible and require review for the intended use. Canadian profile runs are an evaluation activity. This pre-release does not claim clinical, Canadian jurisdictional, or full remote terminology conformance.
