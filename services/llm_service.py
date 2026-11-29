import os
from typing import Any

from dotenv import load_dotenv
from mistralai.client import Mistral

load_dotenv()

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
MISTRAL_MODEL = os.getenv("MISTRAL_MODEL", "mistral-small-4-0-26-03")


def _content_as_text(content: Any) -> str:
    """Normalize Mistral's text or chunked message content to plain text."""
    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):
        chunks = []
        for item in content:
            if isinstance(item, dict):
                item_type = item.get("type")
                text = item.get("text")
            else:
                item_type = getattr(item, "type", None)
                text = getattr(item, "text", None)

            if text and item_type in (None, "text"):
                chunks.append(str(text))

        return "".join(chunks).strip()

    return ""


def mistral_llm(prompt: str) -> str:
    """Generate a JSON response using Mistral Small 4 in the EU region."""
    if not MISTRAL_API_KEY:
        raise RuntimeError("MISTRAL_API_KEY is not configured.")

    try:
        with Mistral(api_key=MISTRAL_API_KEY, server="eu") as client:
            response = client.chat.complete(
                model=MISTRAL_MODEL,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
            )
    except Exception as exc:
        # Do not log prompts, candidate details, API keys, or provider error bodies.
        print(f"[Mistral failed]: {type(exc).__name__}")
        raise RuntimeError(
            "Mistral request failed. Check the API key, model, quota, and service status."
        ) from exc

    if not response.choices:
        raise RuntimeError("Mistral returned no completion choices.")

    content = _content_as_text(response.choices[0].message.content)
    if not content:
        raise RuntimeError("Mistral returned an empty text response.")

    return content
