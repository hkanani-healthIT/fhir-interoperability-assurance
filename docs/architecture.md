# FIMAS — System Architecture

## Version 0.1 Architecture

```mermaid
flowchart TD

    A[Synthetic HL7 V2 PID Segment]
    B[Field and Component Parser]
    C[Input Scope Checks]
    D[Deterministic Transformation]
    E[FHIR R4 Patient Resource]
    F[Mapping Assurance Report]
    G[Expected Output Comparison]
    H[Automated Pytest Tests]
    I[Official FHIR Validator]
    J[Validation Evidence]
    K[Rejected Input Report]

    A --> B
    B --> C
    C -->|Supported input| D
    C -->|Unsupported input| K
    D --> E
    D --> F
    E --> G
    E --> I
    H --> D
    I --> J
```

## Architecture Notes

The transformation engine uses deterministic Python rules.

The assurance report documents successful mappings and
detected input issues.

Expected-output testing and independent FHIR validation
serve different quality assurance objectives.

The external FHIR Validator is currently invoked manually.

All source data is synthetic.

## Future Architecture

```mermaid
flowchart TD

    A[Legacy Healthcare System]
    B[Message Ingestion]
    C[HL7 Parsing]
    D[Configurable Mapping Engine]
    E[Mapping Assurance]
    F[FHIR Validation]
    G[Backend API]
    H[Web Interface]
    I[Validated FHIR Output]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    G --> I
```

The future architecture is conceptual and has not yet
been implemented.