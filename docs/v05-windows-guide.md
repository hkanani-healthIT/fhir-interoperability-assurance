# FIMAS v0.5 Integrated FHIR Conformance Validation

**HIL-001A / HIL-001A-P01** · Windows development guide · December 2, 2026

FIMAS v0.4.0 is complete as of December 2, 2026. The owner confirmed publication of the GitHub pre-release and 105 post-merge tests. This package adds an independent v0.5 entry point over the existing v0.4 mapping and audit APIs. Apply it to a synchronized FIMAS checkout containing v0.4.

## 1. Prepare a Windows development branch

Open PowerShell in the FIMAS repository. Confirm a clean checkout before switching branches. The test interpreter used for this package was Python 3.12.10. If the repository already has a functioning virtual environment, use it.

```powershell
git status --short
git switch main
git pull --ff-only
git switch -c feature/integrated-fhir-conformance

# For a fresh checkout, create the environment using your Python 3.12 executable.
py -3.12 -m venv .venv
$Python = (Resolve-Path .\.venv\Scripts\python.exe).Path
& $Python -m pip install -r requirements.txt
& $Python -m pytest -q
```

Expect 105 tests before applying the ZIP. If `py` opens an installation prompt or fails, substitute the absolute path to your Python 3.12 executable. The commands use the virtual environment directly, so PowerShell script activation is unnecessary.

Extract to a temporary folder and copy the additive files. Replace the ZIP path with the actual download location.

```powershell
$Zip = 'C:\path\to\FIMAS_v0.5_development_files.zip'
$Stage = Join-Path $env:TEMP ('fimas-v05-' + [guid]::NewGuid())
Expand-Archive -LiteralPath $Zip -DestinationPath $Stage
$Overlay = @(
  'src/fhir_validator.py',
  'src/integrated_validation.py',
  'tests/test_integrated_validation.py',
  'docs/v05-windows-guide.md',
  'docs/v05-release-notes.md',
  'validation/v05-validation-evidence.md'
)
foreach ($File in $Overlay) {
  if (Test-Path -LiteralPath $File) { throw "File already exists: $File" }
}
foreach ($File in $Overlay) {
  Copy-Item -LiteralPath (Join-Path $Stage $File) -Destination $File
}
& $Python -m pytest -q tests/test_integrated_validation.py
& $Python -m pytest -q
git status --short
```

Expect 25 simulated tests and 130 total. The three prior ZIPs are incremental overlays. To reconstruct the development base independently, start with the original v0.1 source and overlay v0.2, v0.3 and v0.4 in that order. The published local checkout supplied v0.1 files and the full regression suite for this build. See the evidence for archive fingerprints.

## 2. Run both assurance checks together

Install Java or locate the existing installation. Download `validator_cli.jar` from the official release if needed. Use the tested validator 7.0.8 and record the JAR hash. Adjust these two paths.

```powershell
$Java = (Get-Command java -ErrorAction Stop).Source
$Jar = 'D:\GitHub\tools\validator_cli.jar'
& $Java -version
& $Java -jar $Jar -help
Get-FileHash -Algorithm SHA256 -LiteralPath $Jar

$RunRoot = Join-Path $env:TEMP ('fimas-validation-' + [guid]::NewGuid())
foreach ($Sample in 'adt_001', 'adt_003') {
  $Source = "datasets/hl7v2/$Sample.hl7"
  & $Python -m src.integrated_validation $Source --java $Java --jar $Jar --timeout 180 --out-dir (Join-Path $RunRoot "$Sample-strict")
  "$Sample strict exit $LASTEXITCODE"
  & $Python -m src.integrated_validation $Source --java $Java --jar $Jar --timeout 180 --allow-example-urls --out-dir (Join-Path $RunRoot "$Sample-demo")
  "$Sample demo exit $LASTEXITCODE"
}

$Report = Get-Content (Join-Path $RunRoot 'adt_001-demo/assurance.json') -Raw | ConvertFrom-Json
$Report.semantic_audit.status
$Report.conformance.counts
$Report.conformance.issues | Format-List
Get-FileHash (Join-Path $RunRoot 'adt_001-demo/validated_bundle.json')
```

The Java adapter validates the exact candidate bytes in a temporary directory and reads the JSON output file. It accepts one OperationOutcome directly or a Bundle containing exactly one OperationOutcome. The report contains the original outcome, normalized severities, Java exit code, bounded console excerpts, settings, SHA-256 fingerprints and v0.4 mapping and semantic evidence. For an existing candidate, the report records the audit and hash of the original bytes. The audit command publishes only the report.

| Exit | Report | Meaning |
| --- | --- | --- |
| 0 | `accepted` | Semantic checks passed, structured validator output showed zero fatal/error findings, and Java exited zero. Warnings and information remain visible. |
| 1 | `rejected` | Mapping or semantics rejected the candidate, or the validator reported an error or fatal issue. |
| 2 | `rejected` if a report could be written | Input, validator, or output-path failure. Missing Java/JAR, timeout, missing or malformed JSON and nonzero Java exit without fatal/error findings block acceptance. |

Each run requires a fresh output directory. This prevents stale artifacts and concurrent writers recycling a run. Treat `assurance.json` as the completion marker. A successful conversion also publishes `validated_bundle.json` with the recorded digest. Use new directories for reruns. The mapping remains restricted to the existing synthetic ADT scope and reports its original partial coverage.

### Negative and read-only cases

```powershell
$Wrong = Join-Path $RunRoot 'wrong-rules'
& $Python -m src.integrated_validation --rules mappings/v04_rules_wrong_gender.json --jar $Jar --out-dir $Wrong
$LASTEXITCODE
Test-Path (Join-Path $Wrong 'validated_bundle.json')

$Candidate = Join-Path $RunRoot 'adt_001-demo/validated_bundle.json'
$Audit = Join-Path $RunRoot 'candidate-audit'
& $Python -m src.integrated_validation datasets/hl7v2/adt_001.hl7 --candidate $Candidate --jar $Jar --allow-example-urls --out-dir $Audit

$Down = Join-Path $RunRoot 'missing-jar'
& $Python -m src.integrated_validation --jar (Join-Path $RunRoot 'missing.jar') --out-dir $Down
$LASTEXITCODE
Test-Path (Join-Path $Down 'validated_bundle.json')
```

Wrong rules yield exit 1 with semantic failure and conformance `not_checked`. A missing JAR after semantic success yields exit 2 with conformance `unavailable`. Both withhold the Bundle.

## 3. Reproduce the real HL7 Java invocation

```powershell
$Raw = Join-Path $RunRoot 'raw'
& $Python -m src.mapping_engine --out-dir $Raw
$Bundle = Join-Path $Raw 'configured_bundle.json'
$StrictOutcome = Join-Path $Raw 'strict-operation-outcome.json'
$DemoOutcome = Join-Path $Raw 'demo-operation-outcome.json'
& $Java -jar $Jar $Bundle -version 4.0.1 -tx n/a -output $StrictOutcome -output-style json
"Java exit $LASTEXITCODE"
& $Java -jar $Jar $Bundle -version 4.0.1 -tx n/a -allow-example-urls -output $DemoOutcome -output-style json
"Java exit $LASTEXITCODE"
(Get-Content $StrictOutcome -Raw | ConvertFrom-Json).issue | Group-Object severity
(Get-Content $DemoOutcome -Raw | ConvertFrom-Json).issue | Group-Object severity
```

Validator 7.0.8 advertises `-output` for an OperationOutcome file and `-output-style json` for JSON serialization. The combination produced a standalone OperationOutcome in local runs. Read the file rather than parsing console text. Java's exit status alone is insufficient to establish acceptance. The strict run reports two errors for the synthetic Patient and Encounter identifier namespaces under `example.org`. The synthetic demonstration option tells Java to permit those URLs and is recorded in the report. Keep the default policy for conformance claims outside the synthetic demonstration.

`-tx n/a` disables the remote terminology service. Local package terminology is still available. Package downloads and version lookup can still involve external registry access. The validator fell back to cached packages during testing, so results on a fresh machine may require connectivity and a longer timeout. With a constrained Windows paging file, run Java sequentially. This test environment succeeded with a session-scoped setting of `$env:JAVA_TOOL_OPTIONS = '-Xms64m -Xmx800m -XX:+UseSerialGC -XX:ActiveProcessorCount=2'`. Remove that setting afterward if you added it. Use synthetic data for these commands. Raw outcomes and console excerpts can include resource values and paths.

[Official 7.0.8 release](https://github.com/hapifhir/org.hl7.fhir.core/releases/tag/7.0.8) · [HL7 validator CLI documentation](https://confluence.hl7.org/display/FHIR/Using+the+FHIR+Validator)

## 4. Evaluate Canadian FHIR profiles

| Target | Pinned R4 package | Explicit Patient profile |
| --- | --- | --- |
| CA Core+ 1.2.0 draft | `ca.infoway.io.core#1.2.0-dft-1` | `http://fhir.infoway-inforoute.ca/cacore/StructureDefinition/patient-ca-core` |
| CA Baseline 1.2.0 | `hl7.fhir.ca.baseline#1.2.0` | `http://hl7.org/fhir/ca/baseline/StructureDefinition/profile-patient` |

The CA Core+ package matches the cited guide edition. The registry also lists other drafts. CA Baseline is the published package used as a pinned evaluation target, with HL7 Canada's CI build used to confirm the canonical. Use the package snapshot to own the exact constraints. PS-CA is a patient summary specification with its own document and resources. CA:eReC and provincial exchange guides likewise have workflow-specific scope. The existing ADT collection Bundle does not represent those exchange contracts.

[Infoway release information](https://infoscribe.infoway-inforoute.ca/spaces/PCI/pages/237240629/CA%2BCore%2BRelease%2BInformation) · [CA Core+ package](https://simplifier.net/packages/ca.infoway.io.core/1.2.0-dft-1) · [CA Core+ Patient](https://simplifier.net/guide/ca-core/Index/FHIR-Artifacts/Profiles/Patient-CA-Core?version=1.2.0-dft) · [CA Baseline package](https://simplifier.net/packages/hl7.fhir.ca.baseline/1.2.0) · [HL7 Canada Patient profile](https://build.fhir.org/ig/HL7-Canada/ca-baseline/StructureDefinition-profile-patient.html) · [PS-CA relationship to other specifications](https://simplifier.net/guide/ps-ca/Index/Business-Context/RelationshiptoOtherSpecifications?version=2.1.1-DFT)

Validate the Patient as the root of a separate experiment. Quoting package coordinates keeps the PowerShell commands portable. Loading a package with `-ig` makes its definitions available. Applying a specific constraint requires a suitable root `-profile`, a resource's declared `meta.profile`, or an explicit Bundle entry rule. The integrated `--ig` and `--profile` flags repeat to pass scope through to Java. Use a Bundle-level profile when applying `--profile` to the integrated Bundle. Current ADT output carries no Canadian profile claims.

```powershell
$PatientFile = Join-Path $Raw 'patient.json'
$Patient = (Get-Content $Bundle -Raw | ConvertFrom-Json).entry.resource |
  Where-Object { $_.resourceType -eq 'Patient' }
$Patient | ConvertTo-Json -Depth 50 | Set-Content -Encoding utf8 $PatientFile

& $Java -jar $Jar $PatientFile -version 4.0.1 -tx n/a -allow-example-urls -ig 'ca.infoway.io.core#1.2.0-dft-1' -profile 'http://fhir.infoway-inforoute.ca/cacore/StructureDefinition/patient-ca-core' -output (Join-Path $Raw 'ca-core-patient.json') -output-style json
& $Java -jar $Jar $PatientFile -version 4.0.1 -tx n/a -allow-example-urls -ig 'hl7.fhir.ca.baseline#1.2.0' -profile 'http://hl7.org/fhir/ca/baseline/StructureDefinition/profile-patient' -output (Join-Path $Raw 'ca-baseline-patient.json') -output-style json
```

Check startup output for the intended package version and verify the profile resolved. If the package ID cannot resolve through a configured registry, use the pinned .tgz from the publisher with `-ig 'C:\path\to\package.tgz'`. Transitive packages still need to resolve. Run the two targets separately to avoid canonical collisions. Pair a publisher-supplied valid example with a controlled invalid case, such as dropping `Patient.name` in the CA Core+ draft. Record the canonical, dependency versions, terminology configuration and issue paths. Profile-specific commands are documented experiments and their runtime results are pending. A base R4 result with cached terminology cannot establish Canadian conformance, jurisdictional workflow readiness, or external terminology completeness.

## 5. Log evidence and publish the development pre-release

Record both ADT cases under strict and synthetic conditions, including exit statuses, severity counts, Bundle publication and digest. Compare first-start and warm-cache timings over at least three serial repeats per case when measuring performance. Record Java and validator version, JAR hash, cache state, package list and terminology policy. Compare semantic-only and integrated elapsed times to quantify Java overhead. Record approximate median and range. External converter comparison can be logged as pending when no comparator is available. Keep generated data, raw diagnostic logs, the JAR, package caches and virtual environment outside commits.

Review the diff and include README changes if you update the version or usage. Stage only intended files.

```powershell
git status --short
git add -- src/fhir_validator.py src/integrated_validation.py tests/test_integrated_validation.py docs/v05-windows-guide.md docs/v05-release-notes.md validation/v05-validation-evidence.md
git diff --cached --check
git diff --cached --stat
git diff --cached
git commit -m "Add integrated HL7 FHIR conformance validation"
git push -u origin feature/integrated-fhir-conformance
```

1. In GitHub Desktop use **Preview Pull Request**, or in GitHub open **Compare & pull request**. Set base to `main` and compare to `feature/integrated-fhir-conformance`.
2. Use the title **HIL-001A — FIMAS v0.5 Integrated FHIR Conformance Validation**. Describe the semantic gate, process failure handling, warning policy and actual real-validator evidence. Link the validation document.
3. Review the changed files and actual test results. Merge after review and delete the remote feature branch.
4. Switch to `main`, pull with `git pull --ff-only`, confirm the merge or squash commit and rerun `& $Python -m pytest -q` plus the real smoke tests in fresh directories.
5. In the existing repository, open **Releases → Draft a new release**. Select or create `v0.5.0` at the tested merge commit. Verify the tag target and repository visibility. Use **FIMAS v0.5.0 — Integrated FHIR Conformance Validation**, paste the bundled release notes, and select **Set as a pre-release**. If attaching the development ZIP, verify its SHA-256 first. Publish once the release notes reflect the observed results.

[GitHub release instructions](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository)
