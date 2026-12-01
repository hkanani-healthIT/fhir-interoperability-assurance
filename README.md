# FHIR Interoperability & Mapping Assurance Studio (FIMAS)

![Version](https://img.shields.io/badge/version-0.2.0-blue)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![FHIR](https://img.shields.io/badge/FHIR-R4-orange)
![HL7](https://img.shields.io/badge/HL7-V2.5.1-green)
![Status](https://img.shields.io/badge/status-Proof%20of%20Concept-yellow)

## Project Overview

FIMAS is an independent healthcare interoperability portfolio project exploring reliable transformation of legacy HL7 V2 healthcare data into FHIR resources.

The project emphasizes mapping transparency, data integrity, unsupported-input detection and independent FHIR conformance validation.

## Problem Statement

Healthcare organizations continue to operate systems using different generations of healthcare interoperability standards.

Data transformation between these standards introduces challenges involving incomplete mappings, terminology differences, identifier resolution and potential information loss.

A structurally valid FHIR resource does not necessarily guarantee that source information has been accurately preserved.

## Previous Release — v0.1.0

The initial prototype transforms selected demographic fields from a synthetic HL7 V2 PID segment into a FHIR R4 Patient resource.

### Implemented Capabilities

- HL7 PID field and component parsing
- Identifier namespace resolution
- Medical record identifier type mapping
- Patient name transformation
- Date formatting
- Selected administrative sex terminology mapping
- FHIR Patient resource generation
- Dynamic XHTML narrative generation
- Source-to-target mapping traceability
- Unsupported-input rejection
- Transformation assurance reporting
- Automated expected-output testing
- Independent manual FHIR R4 validation

## Architecture

HL7 V2 Source → Parsing → Input Checks → Deterministic Transformation → FHIR Patient and Assurance Report → Independent Validation

Detailed architecture is available in [System Architecture](docs/architecture.md).

## Validation Results

The initial synthetic Patient example achieved:

| Metric | Result |
|---|---|
| Mapped source elements | 7 |
| Automated tests | 13 passed |
| Expected-output comparison | Passed |
| Independent FHIR validation errors | 0 |
| Independent FHIR validation warnings | 0 |
| Informational message | All OK |

Independent validation was performed against base FHIR R4 using the HL7 FHIR Validator with example URLs permitted for synthetic testing.

See the [Validation Report](validation/patient_001_validation.md) for detailed findings and limitations.

## Current Milestone — v0.2.0

### HL7 ADT Message Processing & Message-Level Assurance

FIMAS now supports ingestion of a restricted synthetic HL7 V2.5.1 ADT A01 message containing MSH, EVN, PID and PV1 segments.

The implementation reuses the original Patient transformation function while adding message metadata extraction, segment-level checks and explicit accounting for information that has not yet been mapped into FHIR.

### Implemented Capabilities

- Restricted ADT A01 message ingestion
- Message type and version identification
- Sending and receiving system metadata extraction
- Message control ID extraction
- Event and visit metadata extraction
- Reusable Patient transformation
- Message-level field accounting
- Unsupported segment and field detection
- Partial-conversion status reporting
- Expanded automated regression testing

### Running the ADT Prototype

```powershell
python -m src.adt_parser
python -m pytest -q
```

Generated outputs:

- `reports/adt_001_patient.json`
- `reports/adt_001_assurance.json`

### Documentation

- [ADT Message Design](docs/adt-message-design.md)
- [ADT Mapping Scope](mappings/adt-message-scope.csv)
- [ADT Validation Evidence](validation/adt_001_validation.md)
- [Existing Converter Benchmark Plan](docs/adt-benchmark-plan.md)

### Implementation Limitations

The successful message status is partial because only a Patient resource is generated.

Event and visit information is retained in the assurance report. FHIR Encounter, MessageHeader, Provenance and Bundle generation remain future development activities.

This is a restricted synthetic demonstration profile, not a general-purpose HL7 V2 conformance validator.

All datasets are synthetic.

## Technology Stack

- Python 3.12
- HL7 V2.5.1 subset
- HL7 FHIR R4
- JSON and CSV
- pytest
- HL7 FHIR Validator CLI
- Java
- Git and GitHub

## Getting Started

Clone the repository and open its root directory.

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the transformation prototype:

```powershell
.\.venv\Scripts\python.exe src/hl7_parser.py
```

Execute the automated tests:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Generated outputs are available in the reports directory.

## Repository Structure

| Directory | Purpose |
|---|---|
| datasets | Synthetic healthcare source data |
| docs | Technical design and architecture |
| examples | Expected FHIR outputs |
| mappings | Source-to-target mapping specifications |
| src | Transformation and assurance implementation |
| tests | Automated tests |
| reports | Generated FHIR resources and assurance reports |
| validation | Independent FHIR validation evidence |
| postman | Reserved for future API testing |

## Documentation

- [Technical Design](docs/project-design.md)
- [System Architecture](docs/architecture.md)
- [Existing Solution Baseline](docs/baseline-comparison.md)
- [FHIR Validation Report](validation/patient_001_validation.md)

## Development Roadmap

- [x] Project initialization
- [x] Synthetic PID dataset
- [x] Source-to-target mapping specification
- [x] Expected FHIR resource definition
- [x] Initial transformation engine
- [x] Mapping assurance report
- [x] Automated testing
- [x] Independent base FHIR R4 validation
- [x] Initial technical documentation
- [ ] Complete HL7 ADT message ingestion
- [ ] Executable converter benchmarking
- [ ] Multi-resource FHIR transformation
- [ ] Configurable mapping rules
- [ ] Integrated FHIR validation
- [ ] Regional profile validation
- [ ] Backend API
- [ ] Interactive web interface

## Current Limitations

This prototype supports a restricted synthetic PID segment and is not a complete HL7 V2 parser or enterprise integration engine.

The mapping CSV is currently a design specification rather than executable configuration.

Independent validation has been performed for one synthetic Patient resource. Regional profile conformance and production readiness have not been established.

## Development Approach

This project combines healthcare informatics, interoperability standards, business analysis, technical implementation and AI-assisted development.

Implementation decisions, tests, validation results and known limitations are documented to support reproducibility and transparent technical evaluation.

## References

- [HL7 FHIR R4](https://hl7.org/fhir/R4/)
- [HL7 V2-to-FHIR Implementation Guide](https://hl7.org/fhir/uv/v2mappings/)
- [Microsoft FHIR Converter](https://github.com/microsoft/FHIR-Converter)
- [HL7 FHIR Validator](https://github.com/hapifhir/org.hl7.fhir.core)

## Disclaimer

All project data is synthetic.

FIMAS is an educational and research proof of concept. It is not a production-ready clinical application and must not be used for patient care or processing real patient information.
