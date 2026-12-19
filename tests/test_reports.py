from datetime import datetime, timezone

from backend.database.models import (
    ResearchReport
)
from backend.services.report_service import (
    generate_pdf
)
from tools.chart_generator import (
    create_verification_chart,
    create_category_chart
)


def create_sample_report():
    return ResearchReport(

        id="test-report-001",

        query="Analyze the Indian EV market",

        title="Indian EV Market Analysis",

        status="completed",

        execution_mode="local",

        execution_time=22.2,

        evidence_count=1,

        revision_count=0,

        support_rate=100.0,

        created_at=datetime.now(timezone.utc),

        report_data={

            "title": "Indian EV Market Analysis",

            "executive_summary": (
                "Sample report for PDF testing."
            ),

            "market_overview": (
                "Illustrative market information."
            ),

            "competitor_analysis": (
                "Sample competitor analysis."
            ),

            "opportunities": [
                "Evaluate new markets"
            ],

            "risks": [
                "Competitive pressure"
            ],

            "recommendations": [
                "Conduct further research"
            ],

            "limitations": [
                "Synthetic test data"
            ],

            "citations": [

                {
                    "evidence_id": "source-1",

                    "title": "Example Source",

                    "url": "https://example.com"
                }
            ]
        },

        fact_check_data={

            "verified_claims": [

                {
                    "claim_id": "claim-1",

                    "statement": "Sample claim",

                    "status": "supported",

                    "evidence_ids": ["source-1"],

                    "explanation": (
                        "Synthetic test verdict"
                    )
                }
            ]
        },

        citation_labels={
            "source-1": "E1"
        },

        data_analysis={

            "rows": 10,

            "columns": 2,

            "metrics": {

                "total_missing_values": 0,

                "duplicate_rows": 0,

                "categorical_statistics": {

                    "company": {

                        "top_values": {

                            "Company A": 6,

                            "Company B": 4
                        }
                    }
                }
            }
        },

        agent_logs=[],

        errors=[]
    )


def test_pdf_generation():
    report = create_sample_report()

    pdf = generate_pdf(report)

    assert isinstance(pdf, bytes)

    assert pdf.startswith(b"%PDF-")

    assert len(pdf) > 1000

    assert pdf.rstrip().endswith(b"%%EOF")


def test_pdf_without_optional_data():
    report = create_sample_report()

    report.data_analysis = {}

    report.fact_check_data = {}

    report.report_data["citations"] = []

    pdf = generate_pdf(report)

    assert pdf.startswith(b"%PDF-")


def test_pdf_special_characters():
    report = create_sample_report()

    report.title = "Market & Business <Analysis>"

    report.report_data["executive_summary"] = (
        "Revenue > costs & expenses."
    )

    pdf = generate_pdf(report)

    assert pdf.startswith(b"%PDF-")


def test_verification_chart():
    claims = [

        {"status": "supported"},

        {"status": "supported"},

        {"status": "uncertain"}
    ]

    chart = create_verification_chart(
        claims
    )

    assert chart is not None


def test_empty_verification_chart():
    assert (
            create_verification_chart([])
            is None
    )


def test_category_chart():
    chart = create_category_chart(

        "company",

        {
            "Company A": 6,

            "Company B": 4
        }
    )

    assert chart is not None
