# FIMAS v0.5 validation evidence

## Baseline and provenance

HIL-001A milestone 4 is complete. The owner confirmed that v0.4.0 was published as a pre-release and the post-merge suite passed 105 tests. The local main checkout identified itself as `d6190e779db53d440a751e7e14e4bf4e32807f4d`. The checkout supplied the v0.1 converter, fixture, regression tests and Python environment. The exact prior archives supplied the v0.2 through v0.4 overlays. All archive source, test, dataset, example and mapping files matched the corresponding checkout files after normalizing line endings. Final automated runs used the exact archive bytes for those files.

| Original archive | SHA-256 |
| --- | --- |
| `FIMAS_v0.2_development_files.zip` | `c79b30af68bfda388efe18766426f7b1b21166d5458927068323f931c6069510` |
| `FIMAS_v0.3_development_files.zip` | `112be4f701d0dc8f0d09f9f3c05fc0b21c64691dc6ec5328b0838600ce74687a` |
| `FIMAS_v0.4_development_files.zip` | `f47037e314e74e2dee45a59aed853616bf55e7a2c8a7c3f008542519971e5c2d` |

Two separately named copies of the v0.3 download had the same digest. The development ZIP contains only the new overlay files.

## Automated tests on Windows

| Run | Observed |
| --- | --- |
| Prior suite on the original archives plus v0.1 checkout files | 105 passed |
| New validator simulations and publishing tests | 25 passed |
| Combined suite | 130 passed |

The simulations exercised clean, warning, information, fatal and error outcomes, nonzero exit codes, malformed or missing JSON, timeout, missing dependencies, command argument handling, exact-byte validation, existing-output protection, read-only candidate audit and skipped Java execution when semantics rejected the mapping.

## Real HL7 Java validator

- Validator 7.0.8, Git commit prefix `f4943db72968`. JAR SHA-256 `c7c901a978bf9edc8511ffc957cdfa64bda72c500c6461cfe97a254d97759407`.
- OpenJDK 21.0.13.1, R4 4.0.1, remote terminology disabled with `-tx n/a`. Package registry lookups fell back to the local cache. Loaded packages included `hl7.fhir.r4.core#4.0.1`, `hl7.fhir.xver-extensions#0.1.0`, `hl7.terminology.r4#6.2.0`, `hl7.fhir.uv.extensions.r4#5.2.0`, `hl7.terminology#7.5.0`, `hl7.terminology.r5#7.5.0` and `hl7.fhir.uv.extensions#5.4.1`.
- The installed CLI help advertised `-output` and `-output-style json`. Direct Java calls returned a JSON OperationOutcome for each strict Bundle. Both Bundles passed all 31 source semantic checks.
- Parallel Java startup exceeded available Windows commit memory. Subsequent integrated runs used serial Java with reduced heap and processor count. The Windows guide records the exact setting and commands.

| Sample | Invocation | FHIR result | Fatal / error / warning / info | Published by v0.5 |
| --- | --- | --- | --- | --- |
| ADT 001 | Integrated, strict | Failed, exit 1 | 0 / 2 / 1 / 1 | No |
| ADT 003 | Integrated, strict | Failed, exit 1 | 0 / 2 / 1 / 1 | No |
| ADT 001 | Integrated, synthetic example URL option | Passed, exit 0 | 0 / 0 / 1 / 0 | Yes |
| ADT 003 | Integrated, synthetic example URL option | Passed, exit 0 | 0 / 0 / 1 / 0 | Yes |

The published bytes matched the candidate digests.

| Sample | SHA-256 |
| --- | --- |
| ADT 001 | `3c0da73d93bdf944bc8f6a7e82acb35464b0f03735be3ef4edbf056579293519` |
| ADT 003 | `1b1de01a8db4e912a05e620e4e7baba7ed8bd6827e319b0f3d4c95d5eed2634b` |

The two strict errors identify example-domain namespaces in the Patient identifier and Encounter identifier. The warning concerns Encounter identifier type `VN` and the extensible R4 IdentifierType value set. These results characterize the existing demo mapping and the tested validator policy. Canadian package and remote terminology execution, time-series benchmarking and external converter comparisons remain pending. See the Windows guide for reproducible experiments and release steps.
