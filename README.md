# FHIR Interoperability and Mapping Assurance Studio (FIMAS)

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![FHIR](https://img.shields.io/badge/FHIR-R4-orange)
![HL7](https://img.shields.io/badge/HL7-V2.5.1-green)
![Status](https://img.shields.io/badge/status-Portfolio%20MVP-success)

FIMAS converts a synthetic HL7 V2 ADT A01 admission message into a FHIR R4 Bundle, then checks whether the source data actually survived the conversion.

A FHIR resource can pass validation and still be wrong. A birth date can shift, an identifier can land in the wrong system, or a field can be dropped without anyone noticing. FIMAS treats that gap as the problem to solve: every output has to pass a source-aware semantic check and the official HL7 FHIR Validator before it is accepted.

This is a learning and portfolio project built on synthetic data. It is not a production integration engine.

## What it does

1. Parses a restricted HL7 V2.5.1 ADT A01 message (MSH, EVN, PID, PV1).
2. Maps it to a FHIR R4 collection Bundle with a Patient, an Encounter and a ward, room and bed Location hierarchy.
3. Applies mapping rules from a JSON configuration file, so a mapping can change without editing code.
4. Runs an independent semantic audit that compares the FHIR output back to the HL7 source (31 checks).
5. Runs the HL7 FHIR Validator and reads its OperationOutcome.
6. Accepts the Bundle only if both checks pass. Otherwise the output is withheld.
7. Writes an assurance report listing every mapped field, every unmapped field, all validator findings, and SHA-256 fingerprints of the input, configuration and output.

A Streamlit interface lets a reviewer pick a sample message, run the pipeline and download the Bundle and the assurance report.

## Architecture

```
HL7 V2 message
  -> Parse and input checks
  -> Configurable mapping (JSON rules)
  -> FHIR R4 collection Bundle
  -> Semantic audit against the source
  -> HL7 FHIR Validator
  -> Accept or withhold, plus assurance report
```

Details: [System Architecture](docs/architecture.md)

## Why the semantic check matters

The project ships an intentionally broken mapping that records a male patient as female. "female" is a valid FHIR code, so a structural check alone has nothing to flag. The semantic audit compares the output to the HL7 source, catches the mismatch, and FIMAS withholds the Bundle before it reaches the validator. You can try this in the Streamlit app by selecting the negative test mapping.

## Quick start (Windows)

Requires Python 3.12 and Java (for the FHIR Validator).

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -r requirements-streamlit.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Then open http://localhost:8501, or double-click `start_fimas.bat`.

Run the tests:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Run integrated validation from the command line (use a new output folder each run):

```powershell
python -m src.integrated_validation --jar "path\to\validator_cli.jar" --allow-example-urls --out-dir reports/demo
```

Setup details: [Windows Development Guide](docs/v05-windows-guide.md) and [Streamlit Guide](docs/v1.0-streamlit-guide.md)

## Release history

| Version | What was added |
|---|---|
| 0.1.0 | HL7 PID segment to FHIR Patient, with mapping traceability and an assurance report. 13 tests, 0 validator errors or warnings. |
| 0.2.0 | Full ADT A01 message ingestion, message metadata, and explicit accounting of unmapped fields. |
| 0.3.0 | Encounter and Location resources, collection Bundle, and reference integrity checks. |
| 0.4.0 | JSON mapping configuration (15 rules) and the separate semantic audit (31 checks). |
| 0.5.0 | Automated HL7 FHIR Validator execution and combined accept or withhold decision. |
| 1.0.0 | Streamlit interface, downloadable Bundle and assurance report. |

Release notes: [v0.5](docs/v05-release-notes.md), [v1.0](docs/v1.0-release-notes.md)

## Evidence

- [Mapping specification](mappings/adt-to-bundle.csv)
- [Patient validation report (v0.1)](validation/patient_001_validation.md)
- [Bundle validation (v0.3)](validation/adt_bundle_validation.md)
- [Validator integration evidence (v0.5)](validation/v05-validation-evidence.md)
- [Final acceptance evidence (v1.0)](validation/v1.0-acceptance-evidence.md)
- [Comparison with existing converters](docs/baseline-comparison.md)

## Limitations

- Supports one restricted, synthetic ADT A01 profile. It is not a general HL7 V2 parser.
- Generates Patient, Encounter and Location only. MessageHeader and Provenance are not created, so conversion is reported as partial.
- The JSON mapping format is my own educational format, not the FHIR Mapping Language or StructureMap.
- The semantic audit covers a defined set of checks, not full semantic equivalence.
- Validation is against base FHIR R4. It does not establish compliance with Canadian profiles.
- No REST API, database, authentication, hosting or real patient data.

## Tech stack

Python 3.12, pytest, Streamlit, HL7 V2.5.1, HL7 FHIR R4, HL7 FHIR Validator (Java), JSON and CSV.

## Repository layout

| Folder | Contents |
|---|---|
| `src` | Parser, mapping engine, semantic audit, validator integration |
| `mappings` | Mapping specifications and JSON rule configurations |
| `datasets` | Synthetic HL7 V2 messages |
| `examples` | Expected FHIR outputs |
| `tests` | Automated tests |
| `reports` | Generated Bundles and assurance reports |
| `validation` | Validation evidence |
| `docs` | Design notes, guides and release notes |

## How this was built

I designed the scope, mapping decisions, test cases and acceptance rules, and used AI coding assistance for parts of the implementation. Decisions, tests, validation results and limitations are documented so the work can be checked.

## References

- [HL7 FHIR R4](https://hl7.org/fhir/R4/)
- [HL7 V2-to-FHIR Implementation Guide](https://hl7.org/fhir/uv/v2mappings/)
- [Microsoft FHIR Converter](https://github.com/microsoft/FHIR-Converter)
- [HL7 FHIR Validator](https://github.com/hapifhir/org.hl7.fhir.core)

## Disclaimer

All data is synthetic. FIMAS is an educational proof of concept and must not be used for patient care or real patient information.

## Author

Harsh Kanani, Markham, ON
[LinkedIn](https://linkedin.com/in/hmk00) | [GitHub](https://github.com/hkanani-healthIT)
