import logging
from functools import lru_cache
from urllib.parse import urlparse

from tavily import TavilyClient

from config.settings import settings
from schemas.evidence import Evidence


logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_tavily_client() -> TavilyClient:

    if not settings.tavily_api_key:
        raise ValueError("Tavily API key is missing")

    return TavilyClient(
        api_key=settings.tavily_api_key
    )


def search_web(
    query: str,
    task_id: str,
    max_results: int | None = None
) -> list[Evidence]:

    query = query.strip()
    if not query:
        raise ValueError("Search query cannot be empty")

    limit = (settings.tavily_max_results if max_results is None else max_results)
    if not 1 <= limit <= 20:
        raise ValueError(
            "max_results must be between 1 and 20"
        )

    client = get_tavily_client()
    logger.info("Starting web search: %s", query)
    try:

        response = client.search(
            query=query,
            search_depth="basic",
            max_results=limit,
            include_answer=False,
            include_raw_content=False
        )
    except Exception as exc:
        logger.error("Web search failed: %s",type(exc).__name__)
        raise RuntimeError(
            "Tavily web search failed"
        ) from exc

    evidence_list = []
    seen_urls = set()

    for result in response.get("results", []):

        url = result.get("url", "").strip()
        content = result.get("content", "").strip()

        if not url or not content:
            continue

        parsed_url = urlparse(url)

        if (parsed_url.scheme not in ("http", "https") or not parsed_url.netloc):
            continue

        if url in seen_urls:
            continue

        seen_urls.add(url)

        score = float(result.get("score") or 0.0)
        score = max(0.0, min(1.0, score))

        evidence = Evidence(
            task_id=task_id,
            title=result.get("title") or "Untitled source",
            url=url,
            content=content[:6000],
            relevance_score=score
        )
        evidence_list.append(evidence)

    logger.info(
        "Web search completed. Sources collected: %d",
        len(evidence_list)
    )
    return evidence_list