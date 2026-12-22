import json
import logging
import os
from functools import lru_cache

import boto3
from dotenv import load_dotenv

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def load_credentials() -> None:
    secret_source = os.getenv(
        "SECRET_SOURCE",
        "local"
    ).lower()

    if secret_source == "aws":
        load_aws_secrets()
    elif secret_source == "local":
        load_dotenv(override=False)
    else:
        raise ValueError(f"Invalid SECRET_SOURCE: {secret_source}")
    validate_credentials()
    logger.info(
        "API credentials loaded successfully from %s",
        secret_source
    )


def load_aws_secrets() -> None:
    region = os.getenv("AWS_REGION","ap-southeast-2")
    secret_name = os.getenv("APP_SECRET_NAME","insightforge/dev/api-keys")
    client = boto3.client("secretsmanager",region_name=region)
    response = client.get_secret_value(SecretId=secret_name)
    credentials = json.loads(response["SecretString"])
    google_key = (
        credentials.get("GOOGLE_API_KEY")
        or credentials.get("GEMINI_API_KEY")
    )

    tavily_key = credentials.get("TAVILY_API_KEY")

    if not google_key or not tavily_key:
        raise RuntimeError(
            "Required API keys are missing from Secrets Manager"
        )

    os.environ["GOOGLE_API_KEY"] = google_key
    os.environ["GEMINI_API_KEY"] = google_key
    os.environ["TAVILY_API_KEY"] = tavily_key


def validate_credentials() -> None:
    google_key = (
        os.getenv("GOOGLE_API_KEY")
        or os.getenv("GEMINI_API_KEY")
    )

    tavily_key = os.getenv("TAVILY_API_KEY")

    if not google_key:
        raise RuntimeError("Gemini API key is missing")

    if not tavily_key:
        raise RuntimeError("Tavily API key is missing")

    os.environ["GOOGLE_API_KEY"] = google_key
    os.environ["GEMINI_API_KEY"] = google_key