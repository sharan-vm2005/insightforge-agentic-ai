import logging
import random
import time


logger = logging.getLogger(__name__)


def is_retryable_error(exc: Exception) -> bool:

    message = str(exc).lower()

    return any(
        marker in message
        for marker in (
            "503",
            "unavailable",
            "high demand",
            "502",
            "504",
            "temporarily overloaded"
        )
    )


def invoke_with_retry(
    runnable,
    messages,
    max_attempts: int = 3,
    initial_delay: float = 5.0
):

    for attempt in range(1, max_attempts + 1):
        try:
            return runnable.invoke(messages)
        except Exception as exc:
            if (not is_retryable_error(exc) or attempt == max_attempts):
                raise
            delay = (
                initial_delay * (2 ** (attempt - 1))
                + random.uniform(0, 1)
            )
            logger.warning(
                "Temporary LLM failure. "
                "Attempt %d/%d. Retrying in %.2f seconds.",
                attempt,
                max_attempts,
                delay
            )
            time.sleep(delay)