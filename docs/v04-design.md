# FIMAS v0.4 — Configurable mapping and semantic assurance

## Scope

Additive educational extension of v0.3. Only the existing synthetic HL7 V2.5.1 ADT A01 local profile is supported (MSH, EVN, PID, PV1, five-resource collection Bundle). The v0.1–v0.3 modules remain unchanged. No production or patient data.

## Architecture

1. `convert_bundle()` from v0.3 accepts the restricted source and creates a resource scaffold with fixed structure, codes, references and bundle-local identities.
2. `mapping_engine.py` validates and executes 15 JSON rules on selected existing scalar leaves of that scaffold using raw source fields. It regenerates narratives. The new trace records rule ID, source, target, operation and actual values. No arbitrary code execution or dynamic resource creation is supported.
3. `semantic_audit.py` compares the candidate against 31 fixed reviewed expectations derived separately from raw source values. It does not use the configuration or rule trace as its oracle. It shares the v0.2 source acceptance gate and v0.3 reference checker, so it is independent of the new configuration, not an independent implementation of all parsing or validation.
4. On audit failure, output is suppressed (and any previous configured Bundle in the selected output directory is removed); the report retains attempted rule values and failures. On success the result remains partial because EVN mappings and MSH resource generation are not implemented.
5. External HL7 FHIR Validator execution remains manual. The converter never sets FHIR conformance to passed.

```mermaid
flowchart TD
 A[Original synthetic HL7] --> B[v0.3 Bundle scaffold]
 C[JSON mapping rules] --> D[Execute 15 rules]
 B --> D
 A --> E[Separate semantic auditor]
 D --> E
 E -->|Passed| F[Output Bundle and report]
 E -->|Failed| G[Report only]
 F --> H[Manual HL7 FHIR Validator]
```

## Rule schema

The JSON root requires exactly `schema_version` (1), `profile` (`fimas-adt-a01-demo`), and `rules` (array). Each rule requires a unique string `id`, a supported `source`, a supported `target`, and `operation` (`copy`, `lookup`, `date`). A `lookup` additionally requires a nonempty string-to-string `table`. Exactly one rule per supported target is required. No unknown properties, duplicate IDs/targets or duplicate JSON keys are accepted. Dot-separated target paths use zero-based list indexes and role aliases Ward/Room/Bed; they are not FHIRPath. The source component coordinates use HL7's one-based numbering.

The default configuration executes 7 Patient, 5 Encounter and 3 Location scalar rules. It is not a full transformation engine: resource creation, identifier coding systems/displays, references and other scaffolding are still fixed in v0.3. The previous 25 field accounting records are retained as baseline accounting on successful conversion; the 15 rule executions are a separate measure, not a completeness percentage.

## Reviewed semantic checks

31 checks: 1 local reference integrity result, 19 selected field/terminology checks, 3 location coding systems, absence of invented Encounter period, 2 identifier cardinalities and 5 generated narrative checks. The audit reads the candidate rather than trusting a trace. It verifies only this restricted shape and selected paths, not every possible resource property or FHIR invariant. A pass does not establish full semantic equivalence or HL7/FHIR conformance. The reviewed contract is fixed in Python; approving different namespace/terminology semantics requires reviewing and changing both contract and configuration with new tests. Do not simply weaken the auditor to pass a bad rule.

The CLI can audit a pre-existing candidate with `--candidate`. This is an early standalone assurance experiment, not support for arbitrary third-party Bundle types or profiles.

## Evidence

CLI reports include SHA-256 fingerprints of original source bytes, rule file bytes and successful output Bundle bytes (or candidate input bytes in audit mode). These establish repeatable file identity, not authenticity or clinical correctness. Rejected cases can contain source-derived values in the rule trace, so only synthetic data is allowed. Store separate experiment outputs in separate directories. The CLI writes directly to disk and is not transactional or concurrency safe.

## Negative-control experiment

`v04_rules_wrong_gender.json` intentionally maps M to female. All 15 rules execute, but the independent contract detects the gender mismatch and generated Patient narrative mismatch. The status is rejected; the Bundle is not emitted. This configuration is a test fixture, never an approved rule set.

## References

- https://hl7.org/fhir/R4/mapping-language.html
- https://hl7.org/fhir/R4/structuremap.html
- https://hl7.org/fhir/R4/validation.html
- https://hl7.org/fhir/uv/v2mappings/ConceptMap-segment-pv1-to-encounter.html

This JSON schema is not the HL7 FHIR Mapping Language or StructureMap. It is a restricted local teaching format.
