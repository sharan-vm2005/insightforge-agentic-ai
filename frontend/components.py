import json

import pandas as pd
import plotly.express as px
import streamlit as st

from collections import Counter
from urllib.parse import urlparse
from frontend.api_client import (
    download_pdf,
    APIError
)

def apply_custom_css():

    st.markdown(
        """
        <style>

        .block-container {
            max-width: 1450px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        [data-testid="stMetric"] {
            background-color: #151E2E;
            border: 1px solid #263449;
            padding: 18px;
            border-radius: 12px;
        }

        [data-testid="stMetricValue"] {
            color: #A5B4FC;
        }

        [data-testid="stSidebar"] {
            background-color: #101827;
        }

        .hero-container {
            background: linear-gradient(
                120deg,
                #1E1B4B,
                #172554,
                #0F172A
            );
            padding: 28px;
            border-radius: 16px;
            border: 1px solid #334155;
            margin-bottom: 24px;
        }

        .hero-title {
            font-size: 32px;
            font-weight: 750;
            color: #F8FAFC;
            margin-bottom: 8px;
        }

        .hero-description {
            font-size: 15px;
            color: #CBD5E1;
        }

        .stButton > button {
            border-radius: 8px;
            font-weight: 600;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


def render_hero():

    st.markdown(
        """
        <div class="hero-container">
            <div class="hero-title">
                InsightForge
            </div>
            <div class="hero-description">
                Multi-Agent Business Research
                & Intelligence Platform
            </div>
            <br>
            <div class="hero-description">
                Research. Analyze. Verify. Decide.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_metrics(report):

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Execution Time",
        f"{report.get('execution_time', 0):.2f}s"
    )

    col2.metric(
        "Evidence Sources",
        report.get("evidence_count", 0)
    )

    col3.metric(
        "Claim Support Rate",
        f"{report.get('support_rate', 0):.1f}%"
    )

    col4.metric(
        "Revision Rounds",
        report.get("revision_count", 0)
    )

    st.caption(
        "Claim support rate measures the proportion "
        "of claims classified as supported by the "
        "fact-checking agent. It is not independently "
        "measured factual accuracy."
    )


def render_list_section(title, items):

    st.subheader(title)

    if not items:
        st.caption("No information available.")
        return

    for item in items:
        st.markdown(f"- {item}")


def render_report_content(report):

    data = report.get("report_data", {})

    st.subheader("Executive Summary")

    st.markdown(
        data.get(
            "executive_summary",
            "Not available"
        )
    )

    st.divider()

    st.subheader("Market Overview")

    st.markdown(
        data.get(
            "market_overview",
            "Not available"
        )
    )

    st.subheader("Competitor Analysis")

    st.markdown(
        data.get(
            "competitor_analysis",
            "Not available"
        )
    )

    if data.get("data_analysis"):

        st.subheader("Dataset Analysis")

        st.markdown(
            data["data_analysis"]
        )

    left, right = st.columns(2)

    with left:

        render_list_section(
            "Growth Opportunities",
            data.get("opportunities", [])
        )

    with right:

        render_list_section(
            "Business Risks",
            data.get("risks", [])
        )

    render_list_section(
        "Strategic Recommendations",
        data.get("recommendations", [])
    )

    limitations = data.get(
        "limitations",
        []
    )

    if limitations:

        st.subheader("Research Limitations")

        for limitation in limitations:
            st.warning(limitation)


def render_verification(report):

    fact_check = report.get(
        "fact_check_data",
        {}
    )

    claims = fact_check.get(
        "verified_claims",
        []
    )

    if not claims:

        st.info(
            "No verified claims are available."
        )

        return

    counts = Counter(
        claim.get("status", "uncertain")
        for claim in claims
    )

    statuses = [
        "supported",
        "unsupported",
        "contradicted",
        "uncertain"
    ]

    colors = {
        "supported": "#22C55E",
        "unsupported": "#F97316",
        "contradicted": "#EF4444",
        "uncertain": "#EAB308"
    }

    chart_data = pd.DataFrame({

        "Status": statuses,

        "Claims": [
            counts.get(status, 0)
            for status in statuses
        ]
    })

    left, right = st.columns([1, 1])

    with left:

        fig = px.pie(
            chart_data,
            names="Status",
            values="Claims",
            hole=0.65,
            color="Status",
            color_discrete_map=colors,
            title="Claim Verification"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=350
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        st.metric(
            "Total Claims",
            len(claims)
        )

        st.metric(
            "Supported Claims",
            counts.get("supported", 0)
        )

        st.metric(
            "Unresolved Claims",
            len(claims)
            - counts.get("supported", 0)
        )

    st.subheader("Claim-by-Claim Verification")

    labels = report.get(
        "citation_labels",
        {}
    )

    for index, claim in enumerate(
        claims,
        start=1
    ):

        status = claim.get(
            "status",
            "uncertain"
        )

        icons = {
            "supported": "🟢",
            "unsupported": "🟠",
            "contradicted": "🔴",
            "uncertain": "🟡"
        }

        icon = icons.get(status, "⚪")

        with st.expander(
            f"{icon} Claim {index} — "
            f"{status.upper()}"
        ):

            st.markdown(
                claim.get("statement", "")
            )

            st.write(
                "**Explanation:**",
                claim.get("explanation", "")
            )

            evidence_ids = claim.get(
                "evidence_ids",
                []
            )

            if evidence_ids:

                evidence_labels = [
                    labels.get(
                        evidence_id,
                        evidence_id
                    )
                    for evidence_id in evidence_ids
                ]

                st.caption(
                    "Evidence: "
                    + ", ".join(evidence_labels)
                )


def render_citations(report):

    citations = report.get(
        "report_data",
        {}
    ).get("citations", [])

    labels = report.get(
        "citation_labels",
        {}
    )

    if not citations:

        st.info(
            "No report citations available."
        )

        return

    st.subheader("Research Sources")

    st.caption(
        f"{len(citations)} sources cited "
        "in the final report."
    )

    for index, citation in enumerate(
        citations,
        start=1
    ):

        evidence_id = citation.get(
            "evidence_id",
            ""
        )

        label = labels.get(
            evidence_id,
            f"Source {index}"
        )

        title = citation.get(
            "title",
            "Untitled source"
        )

        url = citation.get("url", "")

        parsed = urlparse(url)

        with st.container(border=True):

            st.write(f"**[{label}]** {title}")

            st.caption(parsed.netloc)

            if (
                parsed.scheme in ("http", "https")
                and parsed.netloc
            ):

                st.link_button(
                    "Open Source",
                    url
                )


def render_data_analysis(report):

    data = report.get(
        "data_analysis",
        {}
    )

    if not data or not data.get("rows"):

        st.info(
            "No CSV dataset was analyzed "
            "for this report."
        )

        return

    metrics = data.get("metrics", {})

    a, b, c, d = st.columns(4)

    a.metric(
        "Rows",
        data.get("rows", 0)
    )

    b.metric(
        "Columns",
        data.get("columns", 0)
    )

    c.metric(
        "Missing Values",
        metrics.get(
            "total_missing_values",
            0
        )
    )

    d.metric(
        "Duplicate Rows",
        metrics.get(
            "duplicate_rows",
            0
        )
    )

    st.subheader("Dataset Summary")

    st.write(
        data.get("summary", "")
    )

    numeric_stats = metrics.get(
        "numeric_statistics",
        {}
    )

    if numeric_stats:

        st.subheader(
            "Numerical Statistics"
        )

        numeric_df = pd.DataFrame(
            numeric_stats
        ).T

        st.dataframe(
            numeric_df,
            use_container_width=True
        )

        selected_column = st.selectbox(
            "Select numeric column",
            list(numeric_stats.keys()),
            key=f"numeric_{report['id']}"
        )

        stats = numeric_stats[
            selected_column
        ]

        selected_metrics = [
            "min",
            "mean",
            "median",
            "max"
        ]

        chart_df = pd.DataFrame({

            "Statistic": selected_metrics,

            "Value": [
                stats.get(metric)
                for metric in selected_metrics
            ]
        }).dropna()

        fig = px.bar(
            chart_df,
            x="Statistic",
            y="Value",
            color="Statistic",
            title=(
                f"Distribution Summary: "
                f"{selected_column}"
            )
        )

        fig.update_layout(
            template="plotly_dark",
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    categorical_stats = metrics.get(
        "categorical_statistics",
        {}
    )

    if categorical_stats:

        st.subheader(
            "Categorical Analysis"
        )

        selected_category = st.selectbox(
            "Select categorical column",
            list(categorical_stats.keys()),
            key=f"category_{report['id']}"
        )

        category_data = categorical_stats[
            selected_category
        ]

        top_values = category_data.get(
            "top_values",
            {}
        )

        if isinstance(top_values, dict):

            category_df = pd.DataFrame({

                "Category": list(
                    top_values.keys()
                ),

                "Record Count": list(
                    top_values.values()
                )
            })

            if not category_df.empty:

                fig = px.bar(
                    category_df,
                    x="Category",
                    y="Record Count",
                    color="Category",
                    title=(
                        f"Record Frequency: "
                        f"{selected_category}"
                    )
                )

                fig.update_layout(
                    template="plotly_dark",
                    showlegend=False,
                    paper_bgcolor="rgba(0,0,0,0)"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.caption(
                    "Record frequency is not "
                    "sales volume or market share."
                )

    render_list_section(
        "Dataset Insights",
        data.get("insights", [])
    )


def render_agent_logs(report):

    logs = report.get(
        "agent_logs",
        []
    )

    errors = report.get(
        "errors",
        []
    )

    st.subheader(
        "Agent Execution Trace"
    )

    st.caption(
        "Execution logs collected after "
        "the workflow completed."
    )

    if logs:

        for index, log in enumerate(
            logs,
            start=1
        ):

            st.text(
                f"{index:02d} | {log}"
            )

    else:

        st.info(
            "No execution logs available."
        )

    if errors:

        st.subheader("Execution Warnings")

        for error in errors:
            st.warning(error)

    else:

        st.success(
            "No execution errors reported."
        )


def render_download(report):

    st.subheader("Export Research Report")
    st.caption(
        "Download your research report "
        "for documentation, presentation "
        "or further analysis."
    )

    report_id = report["id"]
    report_json = json.dumps(
        report,
        indent=2,
        ensure_ascii=False
    )

    left, right = st.columns(2)

    with left:
        st.download_button(
            label="Download JSON Report",
            data=report_json,
            file_name=(
                f"insightforge_{report_id}.json"
            ),
            mime="application/json",
            key=f"json_download_{report_id}",
            use_container_width=True
        )

    with right:
        pdf_key = f"pdf_bytes_{report_id}"
        if st.button(
            "Prepare PDF Report",
            key=f"prepare_pdf_{report_id}",
            type="primary",
            use_container_width=True

        ):

            try:
                with st.spinner(
                    "Generating PDF report..."
                ):
                    st.session_state[pdf_key] = (
                        download_pdf(report_id)
                    )
            except APIError as exc:
                st.error(str(exc))

        if pdf_key in st.session_state:
            st.download_button(
                label="Download PDF Report",
                data=st.session_state[pdf_key],
                file_name=(
                    f"insightforge_{report_id}.pdf"
                ),
                mime="application/pdf",
                key=f"pdf_download_{report_id}",
                use_container_width=True
            )


def render_full_report(report):
    st.divider()
    st.header(
        report.get(
            "title",
            "Research Report"
        )
    )
    status = report.get(
        "status",
        "unknown"
    )
    if status == "completed":
        st.success(
            "Research completed"
        )
    else:
        st.warning(
            f"Report status: {status}"
        )

    st.caption(
        f"Execution mode: "
        f"{report.get('execution_mode', 'local')}"
        f" | Report ID: {report.get('id', '')}"
    )

    render_metrics(report)

    tabs = st.tabs([
        "Research Report",
        "Data Analytics",
        "Fact Checking",
        "Sources",
        "Agent Logs"
    ])

    with tabs[0]:
        render_report_content(report)

    with tabs[1]:
        render_data_analysis(report)

    with tabs[2]:
        render_verification(report)

    with tabs[3]:
        render_citations(report)

    with tabs[4]:
        render_agent_logs(report)

    st.divider()

    render_download(report)