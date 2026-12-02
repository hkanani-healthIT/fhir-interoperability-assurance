# v0.4 development quick start (Windows)

Create and publish feature/configurable-mapping-assurance from synchronized main. Verify 69 existing tests pass, then extract these nine new files into the repository root. Do not replace prior modules. No new dependencies.

```powershell
python -m src.mapping_engine
python -m src.mapping_engine datasets/hl7v2/adt_003.hl7 --out-dir reports/v04_second
python -m pytest tests/test_configured_mapping.py -q
python -m pytest -q
```

Both conversions should print `Status: partial`, `Rules executed: 15`, `Semantic audit: passed`, `Checks: 31`, `Issues: 0`. Expect 36 new and 105 total tests locally. The development package was tested against actual v0.2/v0.3 archives and a reconstructed v0.1 converter (92 tests in that environment); local results remain to be verified.

```powershell
$bad = Join-Path $env:TEMP ('fimas-v04-bad-' + [guid]::NewGuid().ToString())
python -m src.mapping_engine --rules mappings/v04_rules_wrong_gender.json --out-dir "$bad"
$LASTEXITCODE
Test-Path "$bad\configured_bundle.json"
```

Expected rejection, 15 rules, 31 checks, 2 issues, exit 1 and False. Read `configured_assurance.json` inside $bad. The incorrect rules must never become the default.

```powershell
$audit = Join-Path $env:TEMP ('fimas-v04-audit-' + [guid]::NewGuid().ToString())
python -m src.mapping_engine --candidate reports/v04/configured_bundle.json --out-dir "$audit"
```

Expected audit passed, 31 checks, zero issues. The candidate is not modified. Review `candidate_audit.json` in $audit.

Validate both successful Bundles with the official FHIR Validator as described in validation/v04_validation.md. Fill in actual results. Review v04-design.md and v04-benchmark-plan.md. Update README badge to 0.4.0 and describe the scope honestly. Commit only intended files, use GitHub Desktop to push, review PR into main, merge, synchronize local main, verify tests again, and publish v0.4.0 as a private pre-release. External validation of both generated Bundles is required for the intended release; external competitor benchmarking can remain documented pending.
