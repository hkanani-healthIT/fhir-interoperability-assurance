# # FHIR Interoperability & Mapping Assurance Studio

## Project Overview

The FHIR Interoperability & Mapping Assurance Studio (FIMAS) is an independent healthcare interoperability portfolio project exploring the transformation of legacy HL7 V2 healthcare messages into FHIR R4 resources, with an emphasis on mapping transparency, data integrity and conformance validation.

## Problem Statement

Healthcare organizations continue to operate systems that use different generations of interoperability standards. Transforming data between these standards introduces challenges involving semantic consistency, incomplete mappings, terminology differences, custom fields and potential information loss.

A structurally valid FHIR resource does not necessarily guarantee that the original healthcare information has been accurately or completely preserved.

## Project Objective

Explore and demonstrate a reproducible approach to healthcare data transformation that supports:

- HL7 V2 message parsing
- Transformation into FHIR R4 resources
- Source-to-target mapping traceability
- Detection of missing and unmapped information
- FHIR resource and profile validation
- Transparent transformation assurance reports
- Human review of ambiguous mappings

## Initial Scope

The first development milestone focuses on selected patient demographic fields from the HL7 V2.5.1 PID segment and their transformation into the FHIR R4 Patient resource.

All examples and test datasets are synthetic.

## Proposed Architecture

HL7 V2 Source Message → Parsing → Mapping → FHIR Transformation → Conformance Validation → Mapping Assurance Report

## Planned Technology Stack

- Python
- HL7 V2.5.1
- HL7 FHIR R4
- JSON
- HL7 FHIR Validator
- Postman
- pytest
- GitHub Actions
- Web-based demonstration interface

## Development Roadmap

- [ ] Project initialization and technical design
- [ ] HL7 V2 synthetic test datasets
- [ ] Source-to-target mapping specification
- [ ] Existing converter baseline evaluation
- [ ] Patient resource transformation
- [ ] Mapping assurance and error detection
- [ ] FHIR conformance validation
- [ ] Automated testing
- [ ] Interactive demonstration interface
- [ ] Technical documentation and portfolio release

## Standards and References

- [HL7 FHIR R4 Specification](https://hl7.org/fhir/R4/)
- [HL7 V2-to-FHIR Implementation Guide](https://hl7.org/fhir/uv/v2mappings/)
- [Microsoft FHIR Converter](https://github.com/microsoft/FHIR-Converter)

## Project Status

Early-stage technical exploration and proof-of-concept development. Planned capabilities are not yet implemented.

## Disclaimer

This project uses synthetic healthcare data and is intended for educational, research and portfolio demonstration purposes. It is not a production-ready clinical application and must not be used for patient care or processing real patient information.
