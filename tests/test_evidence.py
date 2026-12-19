from schemas.evidence import (
    Claim,
    VerifiedClaim,
    FactCheckResult
)

from tools.evidence_validator import (
    validate_fact_check
)


def test_fake_evidence_is_rejected():

    claim = Claim(
        statement="EV sales increased by 500%",
        evidence_ids=["fake-source"]
    )

    raw_result = FactCheckResult(
        verified_claims=[
            VerifiedClaim(
                claim_id=claim.claim_id,
                statement=claim.statement,
                status="supported",
                evidence_ids=["fake-source"],
                explanation="Claim is supported"
            )
        ]
    )

    result = validate_fact_check(
        claims=[claim],
        evidence=[],
        result=raw_result
    )

    assert (
        result.verified_claims[0].status
        == "unsupported"
    )

    assert result.requires_revision is True

    assert (
        result.verified_claims[0].evidence_ids
        == []
    )


def test_missing_verdict_is_uncertain():

    claim = Claim(
        statement="EV market growth increased"
    )

    result = validate_fact_check(
        claims=[claim],
        evidence=[],
        result=FactCheckResult()
    )

    assert (
        result.verified_claims[0].status
        == "uncertain"
    )

    assert result.requires_revision is True


def test_original_statement_is_preserved():

    claim = Claim(
        statement="Original factual statement"
    )

    raw_result = FactCheckResult(
        verified_claims=[
            VerifiedClaim(
                claim_id=claim.claim_id,
                statement="Modified statement",
                status="uncertain",
                explanation="Insufficient evidence"
            )
        ]
    )

    result = validate_fact_check(
        claims=[claim],
        evidence=[],
        result=raw_result
    )

    assert (
        result.verified_claims[0].statement
        == claim.statement
    )