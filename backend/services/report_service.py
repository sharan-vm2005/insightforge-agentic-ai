from io import BytesIO
from urllib.parse import urlparse
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from backend.database.models import ResearchReport
from tools.chart_generator import (
    create_verification_chart,
    create_category_chart
)

PRIMARY = colors.HexColor("#4338CA")
DARK = colors.HexColor("#0F172A")
MUTED = colors.HexColor("#64748B")
LIGHT = colors.HexColor("#EEF2FF")


def safe_text(value):
    if value is None:
        return ""

    return escape(str(value)).replace(
        "\n",
        "<br/>"
    )


def build_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="ReportTitle",
            fontName="Helvetica-Bold",
            fontSize=24,
            leading=29,
            textColor=DARK,
            spaceAfter=16
        )
    )

    styles.add(
        ParagraphStyle(
            name="ReportHeading",
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=19,
            textColor=PRIMARY,
            spaceBefore=18,
            spaceAfter=9,
            keepWithNext=True
        )
    )

    styles.add(
        ParagraphStyle(
            name="ReportBody",
            fontName="Helvetica",
            fontSize=10,
            leading=15,
            textColor=DARK,
            spaceAfter=8,
            splitLongWords=True
        )
    )

    styles.add(
        ParagraphStyle(
            name="ReportCaption",
            fontName="Helvetica",
            fontSize=8,
            leading=12,
            textColor=MUTED,
            spaceAfter=8
        )
    )

    styles.add(
        ParagraphStyle(
            name="MetricValue",
            fontName="Helvetica-Bold",
            fontSize=18,
            leading=22,
            textColor=PRIMARY,
            spaceAfter=4
        )
    )
    return styles


def draw_page(canvas, doc):
    width, height = A4
    canvas.saveState()
    canvas.setFont(
        "Helvetica-Bold",
        11
    )
    canvas.setFillColor(PRIMARY)
    canvas.drawString(
        45,
        height - 30,
        "INSIGHTFORGE"
    )

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(
        width - 45,
        height - 30,
        "BUSINESS INTELLIGENCE REPORT"
    )
    canvas.setStrokeColor(PRIMARY)
    canvas.line(
        45,
        height - 40,
        width - 45,
        height - 40
    )

    canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
    canvas.line(
        45,
        42,
        width - 45,
        42
    )
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(
        45,
        28,
        "InsightForge | AI-assisted research"
    )
    canvas.drawRightString(
        width - 45,
        28,
        f"Page {doc.page}"
    )
    canvas.restoreState()


def add_section(story, styles, title, content):
    if not content:
        return

    story.append(
        Paragraph(
            safe_text(title),
            styles["ReportHeading"]
        )
    )

    if isinstance(content, list):
        for item in content:
            story.append(
                Paragraph(
                    "- " + safe_text(item),
                    styles["ReportBody"]
                )
            )
    else:
        story.append(
            Paragraph(
                safe_text(content),
                styles["ReportBody"]
            )
        )


def build_metrics_table(report, styles):
    metrics = [
        (
            "Execution time",
            f"{report.execution_time:.2f}s"
        ),
        (
            "Evidence sources",
            str(report.evidence_count)
        ),
        (
            "Claim support rate",
            f"{report.support_rate:.1f}%"
        ),
        (
            "Revision rounds",
            str(report.revision_count)
        )
    ]

    cells = []

    for label, value in metrics:
        cells.append([
            Paragraph(
                safe_text(label),
                styles["ReportCaption"]
            ),
            Paragraph(
                safe_text(value),
                styles["MetricValue"]
            )
        ])

    table = Table(
        [
            cells[:2],
            cells[2:]
        ],
        colWidths=[245, 245]
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 14),
            ("RIGHTPADDING", (0, 0), (-1, -1), 14),
            ("TOPPADDING", (0, 0), (-1, -1), 12),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ("GRID", (0, 0), (-1, -1), 1, colors.white)
        ])
    )
    return table


def generate_pdf(
        report: ResearchReport
) -> bytes:
    buffer = BytesIO()
    styles = build_styles()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=60,
        bottomMargin=60,
        title=report.title,
        author="InsightForge",
        subject="AI-assisted business intelligence"
    )

    story = []
    data = report.report_data or {}
    fact_check = report.fact_check_data or {}
    dataset = report.data_analysis or {}
    labels = report.citation_labels or {}

    # Report title

    story.append(
        Paragraph(
            safe_text(report.title),
            styles["ReportTitle"]
        )
    )

    metadata = (
        f"Report ID: {report.id}\n"
        f"Generated: {report.created_at}\n"
        f"Execution mode: {report.execution_mode}\n"
        f"Status: {report.status}"
    )

    story.append(
        Paragraph(
            safe_text(metadata),
            styles["ReportCaption"]
        )
    )

    add_section(
        story,
        styles,
        "Research Objective",
        report.query
    )

    story.append(
        Spacer(1, 10)
    )

    # Key metrics
    story.append(
        build_metrics_table(
            report,
            styles
        )
    )

    story.append(
        Spacer(1, 8)
    )

    story.append(
        Paragraph(
            "Claim support rate reflects automated "
            "verification results, not independently "
            "measured factual accuracy.",
            styles["ReportCaption"]
        )
    )

    # Main report sections
    sections = [
        (
            "Executive Summary",
            "executive_summary"
        ),
        (
            "Market Overview",
            "market_overview"
        ),
        (
            "Competitor Analysis",
            "competitor_analysis"
        ),
        (
            "Dataset Analysis",
            "data_analysis"
        ),
        (
            "Growth Opportunities",
            "opportunities"
        ),
        (
            "Business Risks",
            "risks"
        ),
        (
            "Strategic Recommendations",
            "recommendations"
        ),
        (
            "Research Limitations",
            "limitations"
        )
    ]

    for title, key in sections:
        add_section(
            story,
            styles,
            title,
            data.get(key)
        )
    # Dataset statistics

    if dataset.get("rows", 0) > 0:

        metrics = dataset.get(
            "metrics",
            {}
        )

        dataset_summary = [
            f"Rows: {dataset.get('rows', 0):,}",
            f"Columns: {dataset.get('columns', 0)}",
            f"Missing values: "
            f"{metrics.get('total_missing_values', 0):,}",
            f"Duplicate rows: "
            f"{metrics.get('duplicate_rows', 0):,}"
        ]

        add_section(
            story,
            styles,
            "Dataset Statistics",
            dataset_summary
        )

        add_section(
            story,
            styles,
            "Dataset Insights",
            dataset.get("insights", [])
        )

        numeric_stats = metrics.get(
            "numeric_statistics",
            {}
        )

        if numeric_stats:
            story.append(
                Paragraph(
                    "Numerical Summary",
                    styles["ReportHeading"]
                )
            )

            for column, statistics in (numeric_stats.items()):
                values = []
                for name in (
                        "sum",
                        "mean",
                        "median",
                        "min",
                        "max"
                ):

                    value = statistics.get(name)
                    if isinstance(
                            value,
                            (int, float)
                    ):
                        values.append(
                            f"{name.title()}: "
                            f"{value:,.2f}"
                        )

                story.append(
                    Paragraph(
                        safe_text(column)
                        + ": "
                        + safe_text(
                            " | ".join(values)
                        ),
                        styles["ReportBody"]
                    )
                )

        categorical_stats = metrics.get(
            "categorical_statistics",
            {}
        )

        # Limit the PDF to three categorical charts.

        for column, statistics in list(
                categorical_stats.items()
        )[:3]:
            top_values = statistics.get(
                "top_values",
                {}
            )

            if isinstance(top_values, dict):
                chart = create_category_chart(
                    column,
                    top_values
                )
                if chart is not None:
                    story.append(chart)

        if categorical_stats:
            story.append(
                Paragraph(
                    "Record frequency does not "
                    "represent sales volume or "
                    "market share.",
                    styles["ReportCaption"]
                )
            )

    # Fact-checking results

    claims = fact_check.get(
        "verified_claims",
        []
    )

    story.append(
        Paragraph(
            "Claim Verification",
            styles["ReportHeading"]
        )
    )

    chart = create_verification_chart(
        claims
    )

    if chart is not None:
        story.append(chart)
    else:
        story.append(
            Paragraph(
                "No verified claims available.",
                styles["ReportBody"]
            )
        )

    for index, claim in enumerate(
            claims,
            start=1
    ):
        status = claim.get(
            "status",
            "uncertain"
        )
        statement = claim.get(
            "statement",
            ""
        )
        explanation = claim.get(
            "explanation",
            ""
        )
        evidence_ids = claim.get(
            "evidence_ids",
            []
        )
        evidence_labels = [

            labels.get(
                evidence_id,
                evidence_id
            )

            for evidence_id in evidence_ids
        ]
        claim_text = (

            f"Claim {index} "
            f"[{status.upper()}]\n"
            f"{statement}\n"
            f"Explanation: {explanation}\n"

            f"Evidence: "
            f"{', '.join(evidence_labels)}"
        )
        story.append(
            Paragraph(
                safe_text(claim_text),
                styles["ReportBody"]
            )
        )

    # Source citations
    story.append(
        Paragraph(
            "References and Sources",
            styles["ReportHeading"]
        )
    )

    citations = data.get(
        "citations",
        []
    )

    if not citations:
        story.append(
            Paragraph(
                "No citations available.",
                styles["ReportBody"]
            )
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

        url = citation.get(
            "url",
            ""
        )

        story.append(
            Paragraph(
                safe_text(f"[{label}] {title}"),
                styles["ReportBody"]
            )
        )

        parsed = urlparse(url)

        if (
                parsed.scheme in ("http", "https")
                and parsed.netloc
        ):
            escaped_url = escape(
                url,
                {'"': "&quot;"}
            )

            story.append(
                Paragraph(
                    f'<link href="{escaped_url}" '
                    f'color="#4338CA">'
                    f'{safe_text(url)}</link>',
                    styles["ReportCaption"]
                )
            )

    # Execution warnings

    add_section(
        story,
        styles,
        "Execution Warnings",
        report.errors or []
    )

    story.append(
        Spacer(1, 15)
    )

    story.append(
        Paragraph(
            "This report was generated using AI-assisted "
            "research and automated evidence verification. "
            "Important business decisions should be "
            "supported by independent source review.",
            styles["ReportCaption"]
        )
    )

    document.build(
        story,
        onFirstPage=draw_page,
        onLaterPages=draw_page
    )

    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
