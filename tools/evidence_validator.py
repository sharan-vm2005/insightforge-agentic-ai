from schemas.evidence import (
    Evidence,
    Claim,
    VerifiedClaim,
    FactCheckResult
)

from urllib.parse import (
    urlsplit,
    urlunsplit,
    parse_qsl,
    urlencode
)


def normalize_url(url: str) -> str:
    parsed = urlsplit(url)
    tracking_parameters = {
        "fbclid",
        "gclid",
        "ref",
        "fr"
    }

    query_parameters = [
        (key, value)
        for key, value in parse_qsl(
            parsed.query,
            keep_blank_values=True
        )
        if not key.lower().startswith("utm_")
        and key.lower() not in tracking_parameters
    ]

    return urlunsplit((
        parsed.scheme.lower(),
        parsed.netloc.lower(),
        parsed.path.rstrip("/"),
        urlencode(sorted(query_parameters)),
        ""
    ))


def deduplicate_evidence(
    evidence: list[Evidence]
) -> list[Evidence]:

    unique_evidence = {}

    for item in evidence:
        key = normalize_url(item.url)
        existing = unique_evidence.get(key)
        if (
            existing is None
            or item.relevance_score
            > existing.relevance_score
        ):
            unique_evidence[key] = item
    return list(unique_evidence.values())

def validate_fact_check(
    claims: list[Claim],
    evidence: list[Evidence],
    result: FactCheckResult
) -> FactCheckResult:
    valid_evidence_ids = {
        item.evidence_id
        for item in evidence
    }
    verdict_map = {
        item.claim_id: item
        for item in result.verified_claims
    }
    validated_claims = []

    for claim in claims:
        verdict = verdict_map.get(claim.claim_id)

        # Only allow evidence originally cited
        # by this claim and present in our state.
        allowed_ids = (
            set(claim.evidence_ids)
            & valid_evidence_ids
        )
        if verdict is None:
            validated_claims.append(
                VerifiedClaim(
                    claim_id=claim.claim_id,
                    statement=claim.statement,
                    status="uncertain",
                    evidence_ids=[],
                    explanation=(
                        "No verification verdict "
                        "was returned."
                    )
                )
            )
            continue

        verified_ids = list(
            dict.fromkeys(
                evidence_id
                for evidence_id in verdict.evidence_ids
                if evidence_id in allowed_ids
            )
        )

        status = verdict.status
        explanation = verdict.explanation

        if status == "supported" and not verified_ids:
            status = "unsupported"
            explanation = (
                "Claim has no valid supporting "
                "evidence references."
            )

        validated_claims.append(
            VerifiedClaim(
                claim_id=claim.claim_id,
                statement=claim.statement,
                status=status,
                evidence_ids=verified_ids,
                explanation=explanation
            )
        )

    requires_revision = any(
        item.status != "supported"
        for item in validated_claims
    )

    revision_queries = []
    if requires_revision:
        revision_queries = list(
            dict.fromkeys(
                query.strip()
                for query in result.revision_queries
                if query.strip()
            )
        )

        # Fallback if the LLM provides no queries
        if not revision_queries:
            revision_queries = [
                item.statement[:300]
                for item in validated_claims
                if item.status != "supported"
            ]
    return FactCheckResult(
        verified_claims=validated_claims,
        requires_revision=requires_revision,
        revision_queries=revision_queries
    )