from functools import lru_cache

from langchain_core.language_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_aws import ChatBedrockConverse

from config.settings import settings


@lru_cache(maxsize=1)
def get_llm() -> BaseChatModel:

    if settings.llm_provider == "gemini":

        if not settings.google_api_key:
            raise ValueError("Google API key is missing")

        return ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            google_api_key=settings.google_api_key,
            max_retries=0
        )

    elif settings.llm_provider == "bedrock":

        if not settings.bedrock_model_id:
            raise ValueError("Bedrock model ID is missing")

        return ChatBedrockConverse(
            model=settings.bedrock_model_id,
            region_name=settings.aws_region,
            temperature=settings.llm_temperature,
            max_tokens=4096
        )

    raise ValueError(
        f"Unsupported LLM provider: {settings.llm_provider}"
    )