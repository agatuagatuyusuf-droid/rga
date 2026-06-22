"""Context budget manager for preventing model degradation on long conversations.

Ensures the prompt never exceeds MAX_CONTEXT_TOKENS by enforcing a structured budget.
"""

from typing import List, Dict, Optional
from app.config import settings
from app.utils.token_budget import estimate_tokens, get_token_budgets
from app.utils.logger import logger


class ContextAssembly:
    """Represents the assembled context for a single model call."""

    def __init__(self):
        self.system_prompt: str = ""
        self.tenant_context: str = ""
        self.user_context: str = ""
        self.session_summary: str = ""
        self.recent_messages: List[Dict[str, str]] = []
        self.retrieved_knowledge: str = ""
        self.user_question: str = ""

    def to_prompt_string(self) -> str:
        """Assemble the full prompt string from all parts."""
        sections = []

        if self.system_prompt:
            sections.append(f"SYSTEM:\n{self.system_prompt}")
        if self.tenant_context:
            sections.append(f"TENANT CONTEXT:\n{self.tenant_context}")
        if self.user_context:
            sections.append(f"USER CONTEXT:\n{self.user_context}")
        if self.session_summary:
            sections.append(f"SESSION SUMMARY:\n{self.session_summary}")
        if self.recent_messages:
            messages_str = "\n".join(
                f"{m['role'].upper()}: {m['content']}" for m in self.recent_messages
            )
            sections.append(f"RECENT MESSAGES:\n{messages_str}")
        if self.retrieved_knowledge:
            sections.append(f"RETRIEVED KNOWLEDGE:\n{self.retrieved_knowledge}")
        if self.user_question:
            sections.append(f"USER QUESTION:\n{self.user_question}")

        return "\n\n".join(sections)

    def total_tokens(self) -> int:
        return estimate_tokens(self.to_prompt_string())


def _truncate_to_budget(text: str, budget_tokens: int, min_keep: int = 20) -> str:
    """Truncate text to fit within token budget. Returns original if already fits."""
    if estimate_tokens(text) <= budget_tokens:
        return text
    # Binary search for the right length
    chars_per_token = 2  # Conservative for Chinese
    max_chars = budget_tokens * chars_per_token
    if len(text) > max_chars:
        text = text[:max_chars]
        text += "\n[内容已截断]"
    # If still over budget, aggressively halve
    while estimate_tokens(text) > budget_tokens and len(text) > min_keep:
        text = text[:len(text) // 2]
    if len(text) <= min_keep:
        text = "[内容已截断]"
    return text


class ContextManager:
    """Manages context assembly and budget enforcement."""

    def __init__(self):
        self.budgets = get_token_budgets()

    def assemble(
        self,
        system_prompt: str,
        tenant_context: str,
        user_context: str,
        session_summary: str,
        recent_messages: List[Dict[str, str]],
        retrieved_knowledge: str,
        user_question: str,
    ) -> ContextAssembly:
        """Assemble context while enforcing budget constraints."""
        context = ContextAssembly()

        # 1. System prompt - enforce per-component budget
        context.system_prompt = _truncate_to_budget(
            system_prompt, self.budgets["system"]
        )

        # 2. Tenant context - enforce per-component budget
        context.tenant_context = _truncate_to_budget(
            tenant_context, self.budgets["user_identity"] // 2
        )

        # 3. User context - enforce per-component budget
        context.user_context = _truncate_to_budget(
            user_context, self.budgets["user_identity"] // 2
        )

        # 4. Session summary - enforce per-component budget
        context.session_summary = _truncate_to_budget(
            session_summary, self.budgets["summary"]
        )

        # 5. Recent messages: FIRST limit by count, THEN by token budget
        # Step 5a: Limit by RECENT_MESSAGE_LIMIT count
        count_limit = settings.RECENT_MESSAGE_LIMIT
        if len(recent_messages) > count_limit:
            recent_messages = recent_messages[-count_limit:]

        # Step 5b: Fit within token budget (trim oldest first)
        context.recent_messages = self._fit_recent_messages(
            recent_messages, self.budgets["recent_messages"]
        )

        # 6. Retrieved knowledge - enforce per-component budget
        context.retrieved_knowledge = _truncate_to_budget(
            retrieved_knowledge, self.budgets["retrieved_knowledge"]
        )

        # 7. User question (always preserved, but can be truncated if insanely long)
        max_question_budget = self.budgets["safety_margin"]
        context.user_question = _truncate_to_budget(
            user_question, max_question_budget, min_keep=5
        )

        # Final verification and progressive trimming
        max_tokens = settings.MAX_CONTEXT_TOKENS - self.budgets["safety_margin"]
        total = context.total_tokens()
        if total > max_tokens:
            logger.warning(
                "Context still exceeds budget after per-component enforcement",
                extra={"total_tokens": total, "max_tokens": max_tokens},
            )
            context = self._progressive_trim(context, max_tokens)

        return context

    def _fit_recent_messages(
        self, messages: List[Dict[str, str]], budget: int
    ) -> List[Dict[str, str]]:
        """Fit recent messages within token budget, trimming oldest first."""
        fitted = []
        total = 0

        # Process messages from newest to oldest
        for msg in reversed(messages):
            msg_tokens = estimate_tokens(msg["content"])
            if total + msg_tokens <= budget:
                fitted.insert(0, msg)
                total += msg_tokens
            else:
                break

        return fitted

    def _progressive_trim(self, context: ContextAssembly, max_tokens: int) -> ContextAssembly:
        """Progressively trim context until it fits within budget.

        Order:
        1. Remove oldest messages one by one
        2. Remove summary entirely
        3. Reduce knowledge text
        4. Reduce tenant/user context
        5. Reduce system prompt (last resort)
        """
        # Priority 1: Remove all recent messages except the last one (user's question)
        while context.total_tokens() > max_tokens and len(context.recent_messages) > 1:
            context.recent_messages.pop(0)

        # Priority 2: Remove summary
        if context.total_tokens() > max_tokens:
            context.session_summary = ""

        # Priority 3: Aggressively reduce knowledge
        while context.total_tokens() > max_tokens and context.retrieved_knowledge:
            if len(context.retrieved_knowledge) < 30:
                context.retrieved_knowledge = ""
                break
            context.retrieved_knowledge = context.retrieved_knowledge[:len(context.retrieved_knowledge) // 2]

        # Priority 4: Reduce user context
        if context.total_tokens() > max_tokens and len(context.user_context) > 10:
            context.user_context = _truncate_to_budget(context.user_context, 50)

        # Priority 5: Reduce tenant context
        if context.total_tokens() > max_tokens and len(context.tenant_context) > 10:
            context.tenant_context = _truncate_to_budget(context.tenant_context, 50)

        # Priority 6: Reduce system prompt (last resort, minimal content kept)
        if context.total_tokens() > max_tokens and len(context.system_prompt) > 50:
            context.system_prompt = _truncate_to_budget(context.system_prompt, 100)

        return context


# Singleton
context_manager = ContextManager()
