import time

from openai import OpenAI

from src.config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL


class LLMNotConfiguredError(Exception):
    """Raised when LLM_API_KEY is not set and an AI call is attempted."""

    def __init__(self) -> None:
        super().__init__(
            "LLM_API_KEY is not configured. "
            "Set the environment variable or configure it in .env. "
            "CRUD endpoints remain available without an API key."
        )


_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(base_url=LLM_BASE_URL, api_key=LLM_API_KEY)
    return _client


def _ensure_key() -> None:
    if not LLM_API_KEY:
        raise LLMNotConfiguredError()


def chat_completion(
    system_prompt: str,
    user_prompt: str,
    response_format: dict | None = None,
) -> str:
    _ensure_key()
    kwargs: dict = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.3,
        "timeout": 30.0,
    }
    if response_format is not None:
        kwargs["response_format"] = response_format

    last_error: Exception | None = None
    for attempt in range(2):
        try:
            response = _get_client().chat.completions.create(**kwargs)
            return response.choices[0].message.content or ""
        except Exception as exc:
            last_error = exc
            if attempt == 0:
                time.sleep(0.5)

    raise last_error  # type: ignore[misc]
