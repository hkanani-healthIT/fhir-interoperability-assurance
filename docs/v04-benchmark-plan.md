# v0.4 — Semantic assurance evaluation

## Hypothesis

Integration teams may benefit from a source-aware assurance layer that identifies valid-looking but incorrect transformed values. This is an unvalidated product hypothesis, not evidence of customer demand or comparative superiority.

## Reproducible experiment

| Case | Expected result | Actual result |
|---|---|---|
| Default rules, ADT 001 | partial, 15 rules, 31 checks, zero issues | Pending local run |
| Default rules, ADT 003 | partial, 15 rules, 31 checks, zero issues | Pending local run |
| Wrong gender rules, ADT 001 | rejected, 2 failed checks, no output | Pending local run |
| Audit correct candidate | passed, 31 checks | Pending local run |
| Audit changed birth date | failed, no modification of candidate | Pending local run |
| Unsupported version | rejected before rule execution | Pending local run |
| Full local pytest suite | 105 passed | Pending local run |

Record input, rule and output SHA-256 fingerprints from the CLI report, exact commands, versions, actual results and blockers. Compare external validator results separately. If you choose to validate the changed candidate externally, record the real outcome rather than assuming zero errors.

## External converter comparison

Retain the previous Microsoft FHIR Converter benchmark findings or blocker. The v0.4 auditor expects the exact local five-resource collection Bundle; it cannot yet compare arbitrary MessageHeader-based or transaction Bundles. A future adapter must normalize resource selection, identifier namespaces, location semantics and reference topology before an equitable comparison. Do not claim that Microsoft lacks semantic assurance without evidence. Evaluate diagnostic clarity, mutation detection, mapping setup and operator review effort on comparable inputs.

## Commercial validation

Interview integration analysts, interface engineers, implementation leads and QA managers. Ask about recent mapping defects, current checks, time spent troubleshooting, who approves mapping rules and who owns tooling budgets. Ask for a synthetic or authorized de-identified example only if appropriate safeguards exist. Do not interpret a successful negative-control experiment as proven demand.
