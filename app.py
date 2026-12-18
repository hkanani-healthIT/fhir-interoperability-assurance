"""FIMAS v1.0 portfolio MVP — local Streamlit interface for synthetic data only."""
from __future__ import annotations

import json
import os
import shutil

import streamlit as st

def _arrow_safe_rows(rows):
    """Convert nested values to strings for Arrow-safe Streamlit tables."""
    safe_rows = []

    for row in rows:
        if not isinstance(row, dict):
            continue

        safe_row = {}

        for key, value in row.items():
            if isinstance(value, (dict, list, tuple)):
                value = json.dumps(
                    value,
                    ensure_ascii=False,
                    sort_keys=True,
                )
            elif value is None:
                value = ""
            else:
                value = str(value)

            safe_row[str(key)] = value

        safe_rows.append(safe_row)

    return safe_rows

from src.portfolio import RULESETS, SOURCES, build_download_report, run_assurance

st.set_page_config(
    page_title="FIMAS | Interoperability Assurance Studio",
    page_icon="🧩",
    layout="wide",
)

DEFAULT_JAR = os.environ.get(
    "FIMAS_VALIDATOR_JAR", r"D:\GitHub\tools\validator_cli.jar"
)
DEFAULT_JAVA = shutil.which("java") or "java"

st.title("FIMAS")
st.caption("FHIR Interoperability & Mapping Assurance Studio")
st.markdown(
    "Explore a restricted synthetic HL7 V2.5.1 ADT A01 workflow, transform it "
    "into a FHIR R4 collection Bundle, and review mapping, semantic and "
    "independent conformance assurance."
)

with st.sidebar:
    st.header("Validation configuration")
    java_executable = st.text_input("Java executable", value=DEFAULT_JAVA)
    validator_jar = st.text_input("FHIR Validator JAR", value=DEFAULT_JAR)
    timeout = st.number_input(
        "Validator timeout (seconds)", min_value=30, max_value=300,
        value=180, step=30,
    )
    allow_example_urls = st.checkbox(
        "Allow example.org URLs for synthetic demonstration",
        value=True,
        help=(
            "This option is only for the supplied synthetic demonstration "
            "fixtures. It does not establish production or jurisdictional conformance."
        ),
    )
    st.divider()
    st.caption("FIMAS v1.0.0 · Python 3.12 · FHIR R4")
    st.caption("Synthetic data only. Do not enter real patient information.")

with st.form("fimas_run_form"):
    st.subheader("Transformation workspace")
    col1, col2 = st.columns(2)
    with col1:
        source_id = st.selectbox(
            "Synthetic HL7 ADT message",
            options=list(SOURCES),
            format_func=lambda key: SOURCES[key]["label"],
        )
    with col2:
        ruleset_id = st.selectbox(
            "Mapping configuration",
            options=list(RULESETS),
            format_func=lambda key: RULESETS[key]["label"],
        )
    submitted = st.form_submit_button(
        "Transform & validate", type="primary", width="stretch"
    )

if submitted:
    try:
        with st.spinner(
            "Running transformation, semantic assurance and FHIR validation..."
        ):
            report, bundle_bytes, exit_code = run_assurance(
                source_id,
                ruleset_id,
                validator_jar,
                java=java_executable,
                timeout=int(timeout),
                allow_example_urls=allow_example_urls,
            )
        st.session_state["fimas_last_run"] = {
            "report": report,
            "bundle": bundle_bytes,
            "exit_code": exit_code,
            "source_id": source_id,
            "ruleset_id": ruleset_id,
        }
    except (OSError, ValueError) as exc:
        st.error(f"FIMAS could not start this run: {exc}")

last_run = st.session_state.get("fimas_last_run")
if last_run:
    report = last_run["report"]
    bundle_bytes = last_run["bundle"]
    semantic = report.get("semantic_audit", {})
    conformance = report.get("conformance", {})
    counts = conformance.get("counts", {})
    total_fhir_errors = counts.get("fatal", 0) + counts.get("error", 0)

    st.divider()
    st.subheader("Assurance result")
    if report.get("status") == "accepted" and bundle_bytes is not None:
        st.success("Accepted — semantic assurance and FHIR conformance passed.")
    else:
        st.error("Not accepted — review the findings below. No FHIR Bundle is published.")

    metric_cols = st.columns(4)
    metric_cols[0].metric("Overall status", report.get("status", "unknown"))
    metric_cols[1].metric("Semantic assurance", semantic.get("status", "not_checked"))
    metric_cols[2].metric("FHIR conformance", conformance.get("status", "not_checked"))
    metric_cols[3].metric("FHIR errors", total_fhir_errors)

    if counts.get("warning", 0):
        st.warning(
            f"The validator reported {counts['warning']} warning(s). "
            "Warnings remain visible and require review even when the candidate is accepted."
        )
    if conformance.get("status") == "unavailable":
        st.warning(
            "The external validator was unavailable. Check the Java executable, "
            "validator JAR path and timeout in the sidebar."
        )
        if conformance.get("reason"):
            st.caption(conformance["reason"])
    if report.get("input_error"):
        st.error(report["input_error"])

    overview_tab, bundle_tab, mapping_tab, findings_tab = st.tabs(
        ["Overview", "FHIR Bundle", "Mapping & semantic checks", "FHIR findings"]
    )

    with overview_tab:
        st.markdown("**Traceability fingerprints**")
        fingerprint_cols = st.columns(3)
        fingerprint_cols[0].caption("Source SHA-256")
        fingerprint_cols[0].code(report.get("source_sha256", "Not available"))
        fingerprint_cols[1].caption("Mapping SHA-256")
        fingerprint_cols[1].code(report.get("rules_sha256", "Not available"))
        fingerprint_cols[2].caption("Candidate SHA-256")
        fingerprint_cols[2].code(report.get("candidate_sha256", "Not available"))
        st.markdown("**FHIR validation summary**")
        st.json({
            "FHIR version": conformance.get("fhir_version"),
            "fatal": counts.get("fatal", 0),
            "error": counts.get("error", 0),
            "warning": counts.get("warning", 0),
            "information": counts.get("information", 0),
            "validator return code": conformance.get("return_code"),
        })

    with bundle_tab:
        if bundle_bytes is None:
            st.info("No Bundle is available because this run was not accepted.")
        else:
            bundle = json.loads(bundle_bytes.decode("utf-8"))
            entries = bundle.get("entry", [])
            st.write(f"**{len(entries)} resources** in the accepted collection Bundle.")
            for index, entry in enumerate(entries, start=1):
                resource = entry.get("resource", {})
                resource_type = resource.get("resourceType", "Unknown")
                label = resource_type
                if resource_type == "Patient":
                    name = (resource.get("name") or [{}])[0]
                    label += (
                        f" — {(name.get('given') or [''])[0]} "
                        f"{name.get('family', '')}"
                    ).strip()
                elif resource_type == "Encounter":
                    label += (
                        f" — {(resource.get('identifier') or [{}])[0].get('value', '')}"
                    )
                elif resource_type == "Location":
                    label += f" — {resource.get('name', '')}"
                with st.expander(f"{index}. {label}"):
                    st.json(resource)
            st.download_button(
                "Download accepted FHIR Bundle",
                data=bundle_bytes,
                file_name=f"fimas_{last_run['source_id']}_bundle.json",
                mime="application/fhir+json",
                use_container_width=True,
            )

    with mapping_tab:
        mapping = report.get("mapping", {})
        trace = mapping.get("rule_trace", [])
        checks = semantic.get("checks", [])
        if trace:
            st.markdown("**Executable mapping trace**")
            st.dataframe(_arrow_safe_rows(trace), width="stretch", hide_index=True)
        if checks:
            st.markdown("**Independent semantic checks**")
            st.dataframe(_arrow_safe_rows(checks), width="stretch", hide_index=True)
        if semantic.get("issues"):
            st.markdown("**Semantic issues**")
            st.dataframe(_arrow_safe_rows(semantic["issues"]),
    width="stretch",
    hide_index=True,)

    with findings_tab:
        issues = conformance.get("issues", [])
        if issues:
            st.dataframe(_arrow_safe_rows(issues), width="stretch", hide_index=True)
        else:
            st.info("No normalized FHIR issues were returned for this run.")
        if conformance.get("reason"):
            st.warning(conformance["reason"])

    report_bytes = build_download_report(
        report, last_run["source_id"], last_run["ruleset_id"]
    )
    st.download_button(
        "Download assurance report (JSON)",
        data=report_bytes,
        file_name=f"fimas_{last_run['source_id']}_assurance.json",
        mime="application/json",
        width="stretch",
    )
else:
    st.info("Select a synthetic source message and mapping configuration, then run FIMAS.")

st.divider()
st.caption(
    "Portfolio proof of concept. Restricted synthetic ADT A01 profile; base FHIR R4 validation. "
    "Not a general HL7 parser, clinical application or production integration engine."
)
