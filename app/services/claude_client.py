from anthropic import Anthropic, APIError

from app.core.config import settings
from app.core.prompts import SYSTEM_PROMPT

_client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def ask_claude(history: list[dict]) -> str:
    try:
        response = _client.messages.create(
            model=settings.LLM_MODEL,
            max_tokens=settings.MAX_TOKENS,
            system=SYSTEM_PROMPT,
            messages=history,
        )
    except APIError as exc:
        raise RuntimeError(f"Anthropic API error: {exc}") from exc
    return "".join(block.text for block in response.content if block.type == "text")
