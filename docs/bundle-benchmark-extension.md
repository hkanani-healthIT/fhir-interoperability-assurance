# FIMAS v0.3 — Benchmark extension

Retain the v0.2 benchmark plan and actual results/blockers. Do not claim superiority without execution and comparable configuration.

Use adt_001.hl7 and adt_003.hl7 as synthetic inputs. Record SHA256, external converter version or commit, templates, configuration and output scope. The HL7 V2 source version is 2.5.1; verify whether external templates match. A converter may produce a message Bundle while FIMAS produces a collection Bundle: compare only equivalent mapped elements, not raw JSON or resource count as a quality score.

| Dimension | FIMAS | External converter | Evidence / differences |
|---|---|---|---|
| Patient fields | Pending local run | Pending | |
| Visit ID and namespace | Pending local run | Pending | |
| Encounter class/status | Pending local run | Pending | |
| Location names/hierarchy | Pending local run | Pending | |
| Patient/Encounter links | Pending local run | Pending | |
| Unsupported version/field handling | Pending local run | Pending | |
| FHIR conformance | Pending | Pending | |
| Mapping trace and deferred data | Pending local run | Pending | |

If execution is blocked, specify the actual blocker and leave external results pending. Separate customer discovery (buyer, frequency, cost of mapping defects, current tools and willingness to pay) from technical validation.
