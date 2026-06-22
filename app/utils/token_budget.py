"""Token budget calculation and enforcement utilities."""

from app.config import settings


def estimate_tokens(text: str) -> int:
    """Roughly estimate the number of tokens in a text string.

    Uses ~4 characters per token as a conservative estimate for Chinese/English mixed text.
    """
    return len(text) // 2 + 1


def get_token_budgets() -> dict:
    """Return the token budget breakdown as token counts."""
    max_tokens = settings.MAX_CONTEXT_TOKENS
    return {
        "system": int(max_tokens * settings.CONTEXT_BUDGET_SYSTEM / 100),
        "user_identity": int(max_tokens * settings.CONTEXT_BUDGET_USER_IDENTITY / 100),
        "summary": int(max_tokens * settings.CONTEXT_BUDGET_SUMMARY / 100),
        "recent_messages": int(max_tokens * settings.CONTEXT_BUDGET_RECENT_MESSAGES / 100),
        "retrieved_knowledge": int(max_tokens * settings.CONTEXT_BUDGET_KNOWLEDGE / 100),
        "safety_margin": int(max_tokens * settings.CONTEXT_BUDGET_SAFETY_MARGIN / 100),
    }


def enforce_token_budget(text: str, budget: int) -> str:
    """Truncate text to fit within the token budget."""
    if estimate_tokens(text) <= budget:
        return text
    # Truncate to ~budget tokens (4 chars per token)
    max_chars = budget * 4
    return text[:max_chars] + "\n\n[内容已截断...]"
