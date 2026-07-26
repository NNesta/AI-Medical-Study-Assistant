"""
Thin wrapper around the Anthropic Python SDK.

Keeping this in its own file means the rest of the app never needs to
know the details of how we talk to the Claude API.
"""

from anthropic import Anthropic, APIError

from app.core.config import settings
from app.core.prompts import SYSTEM_PROMPT

_client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def ask_claude(history: list[dict]) -> str:
    """
    Send the conversation history to Claude and return the text reply.

    `history` is a list of {"role": "user"/"assistant", "content": str}
    in chronological order - this is what gives the model "memory" of
    the conversation so far.
    """
    try:
        response = _client.messages.create(
            model=settings.LLM_MODEL,
            max_tokens=settings.MAX_TOKENS,
            system=SYSTEM_PROMPT,
            messages=history,
        )
    except APIError as exc:
        # Bubble up a clean error message; the API route turns this into a 502.
        raise RuntimeError(f"Anthropic API error: {exc}") from exc

    # response.content is a list of content blocks; we only expect text blocks here.
    return "".join(block.text for block in response.content if block.type == "text")
