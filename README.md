# FHIR Interoperability & Mapping Assurance Studio (FIMAS)

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![FHIR](https://img.shields.io/badge/FHIR-R4-orange)
![HL7](https://img.shields.io/badge/HL7-V2.5.1-green)
![Status](https://img.shields.io/badge/status-Portfolio%20MVP-success)

## Project Overview

FIMAS is an independent healthcare interoperability portfolio project exploring reliable transformation of legacy HL7 V2 healthcare data into FHIR resources.

The project emphasizes mapping transparency, data integrity, unsupported-input detection and independent FHIR conformance validation.

## Problem Statement

Healthcare organizations continue to operate systems using different generations of healthcare interoperability standards.

Data transformation between these standards introduces challenges involving incomplete mappings, terminology differences, identifier resolution and potential information loss.

A structurally valid FHIR resource does not necessarily guarantee that source information has been accurately preserved.

## Previous Release — v0.4.0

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

## Current Milestone — v0.3.0

### Multi-Resource FHIR Transformation

FIMAS extends its existing restricted HL7 V2.5.1 ADT A01 transformation capability to generate linked FHIR R4 resources.

The implementation reuses the original Patient converter and ADT message parser while introducing Encounter generation, Location hierarchy construction, collection Bundle generation and local reference integrity checks.

### Implemented Capabilities

- FHIR Patient resource generation
- FHIR Encounter resource generation
- Visit identifier and encounter class mapping
- Ward, room and bed Location resources
- Patient-to-Encounter relationships
- Location hierarchy using partOf references
- Deterministic bundle-local UUIDs
- FHIR collection Bundle generation
- Local reference integrity checks
- Enhanced source information accounting
- Multi-patient synthetic test coverage
- Automated regression and reference mutation testing

### Running the Multi-Resource Prototype

```powershell
python -m src.bundle_parser
python -m src.bundle_parser datasets/hl7v2/adt_003.hl7 --out-dir reports/v03_second
python -m pytest -q
```

### Generated Outputs

- `reports/adt_bundle.json`
- `reports/adt_bundle_assurance.json`
- `reports/v03_second/adt_bundle.json`
- `reports/v03_second/adt_bundle_assurance.json`

### Documentation

- [Multi-Resource Architecture](docs/bundle-design.md)
- [ADT-to-Bundle Mapping Specification](mappings/adt-to-bundle.csv)
- [Independent Bundle Validation](validation/adt_bundle_validation.md)
- [Benchmark Extension](docs/bundle-benchmark-extension.md)

### Current Limitations

The implementation generates a collection Bundle containing a Patient, Encounter and three Location resources.

Conversion remains partial because event and message metadata have not been fully transformed into FHIR resources.

The implementation does not create MessageHeader or Provenance resources, perform server transactions, establish enterprise patient identity or provide production healthcare integration.

All project data is synthetic.

## Current Milestone — v0.4.0

### Configurable Mapping Engine & Advanced Mapping Assurance

FIMAS introduces executable JSON mapping configurations and a separate source-aware semantic assurance component.

The implementation extends the existing restricted HL7 V2.5.1 ADT A01 transformation pipeline while preserving the previously implemented Patient, Encounter and Location resources.

### Implemented Capabilities

- Executable JSON mapping configurations
- Configuration structure and rule validation
- 15 configurable scalar mapping rules
- Direct copy, lookup and date transformation operations
- Rule-level transformation traceability
- Separate runtime semantic assurance
- 31 selected semantic checks
- Detection of incorrect transformation configurations
- Standalone auditing of compatible FHIR Bundles
- Output suppression when semantic discrepancies are detected
- SHA-256 input, configuration and output fingerprints
- Automated candidate mutation testing

### Running the Configurable Transformation

```powershell
python -m src.mapping_engine
python -m src.mapping_engine datasets/hl7v2/adt_003.hl7 --out-dir reports/v04_second
python -m pytest -q
```

### Standalone Semantic Assurance

```powershell
python -m src.mapping_engine --candidate reports/v04/configured_bundle.json
```

### Generated Outputs

- `reports/v04/configured_bundle.json`
- `reports/v04/configured_assurance.json`
- `reports/v04_second/configured_bundle.json`
- `reports/v04_second/configured_assurance.json`

### Documentation

- [Configurable Mapping Design](docs/v04-design.md)
- [Quick Start Guide](docs/v04-quick-start.md)
- [Semantic Assurance Benchmark](docs/v04-benchmark-plan.md)
- [Independent FHIR Validation](validation/v04_validation.md)

### Implementation Limitations

The configurable mapping engine operates on selected values within the existing five-resource collection Bundle structure.

Resource creation, reference construction and certain derived elements remain implemented by the previous transformation modules.

The separate semantic auditor evaluates a restricted demonstration contract. It does not provide complete semantic equivalence checking or comprehensive validation of arbitrary third-party FHIR Bundles.

The JSON rule configuration is a project-specific educational format rather than an implementation of the official FHIR Mapping Language or StructureMap.

Independent FHIR conformance validation remains manual.

All project datasets are synthetic.

## Current Milestone — v0.5.0

### Integrated FHIR Conformance Validation

FIMAS extends its existing configurable transformation and semantic assurance capabilities with automated execution of the official HL7 FHIR Validator.

The integrated workflow evaluates source-aware semantic expectations and external FHIR conformance before accepting generated FHIR R4 Bundles.

### Implemented Capabilities

- Automated Java-based FHIR validator execution
- Configurable Java executable and validator JAR paths
- Structured FHIR OperationOutcome processing
- Fatal, error, warning and informational finding extraction
- Consolidated mapping, semantic and conformance reporting
- Validator timeout and missing dependency handling
- Output suppression on semantic or conformance failure
- Read-only validation of existing compatible FHIR Bundles
- Implementation guide and profile configuration
- SHA-256 exact-byte validation traceability
- Protection against reuse of existing output directories
- Explicit synthetic example URL validation policy

### Running Integrated Validation

```powershell
python -m src.integrated_validation --jar "D:\GitHub\tools\validator_cli.jar" --allow-example-urls --out-dir reports/v05_demo
```

Use a new output directory for every run.

### Automated Regression Testing

```powershell
python -m pytest -q
```

### Documentation

- [Windows Development Guide](docs/v05-windows-guide.md)
- [Validation Evidence](validation/v05-validation-evidence.md)
- [Release Notes](docs/v05-release-notes.md)

### Implementation Limitations

The implementation retains the restricted synthetic HL7 V2.5.1 ADT A01 profile and FHIR R4 collection Bundle structure.

Acceptance requires successful source-aware semantic assurance, no fatal or error conformance findings, and successful validator execution.

Warnings remain visible and require review.

Remote terminology validation is disabled by default. Canadian implementation guide support is an experimental evaluation activity and does not establish Canadian jurisdictional compliance.

All project datasets are synthetic. This application is not intended for clinical or production use.

## Final Release — v1.0.0

### Streamlit Portfolio MVP

FIMAS is completed as a focused, interactive healthcare interoperability portfolio proof of concept.

The Streamlit application provides a user interface over the existing Python transformation and assurance engine. It preserves the restricted synthetic HL7 V2.5.1 ADT A01 workflow, configurable mapping, independent semantic assurance and integrated base FHIR R4 validation.

### Implemented capabilities

- Synthetic ADT 001 and ADT 003 fixture selection
- Configurable default and intentional negative-test mapping selection
- Existing integrated assurance engine reused without a separate REST API
- Five-resource FHIR R4 collection Bundle display
- Executable mapping trace and independent semantic-check display
- FHIR validation findings and warning review
- SHA-256 traceability fingerprints
- Downloadable accepted FHIR Bundle
- Downloadable JSON assurance report
- One-command Windows launcher

### Run the application

Install the optional Streamlit dependency:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-streamlit.txt
```

Start FIMAS:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Alternatively, double-click `start_fimas.bat`.

Open http://localhost:8501.

### Automated tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Record the actual final test count and local validation evidence in `validation/v1.0-acceptance-evidence.md`.

### Documentation

- [Streamlit MVP Development Guide](docs/v1.0-streamlit-guide.md)
- [Final Release Notes](docs/v1.0-release-notes.md)
- [Acceptance Evidence](validation/v1.0-acceptance-evidence.md)

### Final scope and limitations

FIMAS is a restricted synthetic-data portfolio MVP. It is not a general-purpose HL7 parser, clinical application or production healthcare integration engine.

The final release does not include a REST API, Postman integration, SQL database, authentication, cloud hosting or real patient-data processing.

Base FHIR R4 validation does not establish Canadian jurisdictional profile compliance. All demonstration data is synthetic.
```

## 3. Update the development roadmap

Replace the old future-work checklist with a completed-project summary. Preserve the separate known-limitations section.

```markdown
## Development Roadmap

- [x] Project initialization and synthetic PID transformation
- [x] Restricted HL7 V2.5.1 ADT A01 processing
- [x] Multi-resource FHIR R4 collection Bundle generation
- [x] Configurable JSON mapping engine
- [x] Independent semantic assurance
- [x] Integrated HL7 FHIR Validator execution
- [x] SHA-256 transformation and validation traceability
- [x] Automated regression testing
- [x] Streamlit portfolio interface
- [x] Downloadable FHIR Bundle and assurance report
- [x] Final v1.0.0 portfolio release

FIMAS is complete as a portfolio MVP. Further product expansion is outside the current project scope.
```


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

## Development Roadmap

- [x] Project initialization and synthetic PID transformation
- [x] Restricted HL7 V2.5.1 ADT A01 processing
- [x] Multi-resource FHIR R4 collection Bundle generation
- [x] Configurable JSON mapping engine
- [x] Independent semantic assurance
- [x] Integrated HL7 FHIR Validator execution
- [x] SHA-256 transformation and validation traceability
- [x] Automated regression testing
- [x] Streamlit portfolio interface
- [x] Downloadable FHIR Bundle and assurance report
- [x] Final v1.0.0 portfolio release

FIMAS is complete as a portfolio MVP. Further product expansion is outside the current project scope.

## Current Limitations

## Known Limitations

FIMAS supports a restricted synthetic HL7 V2.5.1 ADT A01 demonstration profile and a restricted FHIR R4 collection Bundle structure. It is not a general-purpose HL7 parser or production integration engine.

Base FHIR R4 validation does not establish Canadian jurisdictional profile compliance. Terminology warnings and profile limitations remain documented.

The final release does not include a REST API, Postman integration, SQL database, authentication, cloud hosting, arbitrary HL7 upload or real patient-data processing.

All demonstration data is synthetic. FIMAS is not intended for clinical decision-making, patient care or production use.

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
