"""Prompt builder for constructing the final LLM prompt.

Assembles system instructions, tenant/user context, session summary,
recent messages, retrieved knowledge, and the user question into
a structured prompt with proper formatting and budget enforcement.
"""

from typing import List, Dict, Optional
from app.config import settings
from app.services.context_manager import context_manager, ContextAssembly
from app.utils.logger import logger


SYSTEM_PROMPT_TEMPLATE = """你是企业内部知识库助手。
你必须基于提供的知识库内容回答。
如果知识库没有明确依据，必须说"知识库中没有找到明确依据"。
不得编造企业制度、价格、合同、流程。
不得泄露其他企业、其他部门、其他员工的信息。
回答应简洁、准确，基于提供的事实。"""


def build_prompt(
    tenant_info: str,
    user_info: str,
    session_summary: str,
    recent_messages: List[Dict[str, str]],
    retrieved_knowledge: str,
    user_question: str,
) -> ContextAssembly:
    """Build a complete, budget-enforced prompt for the LLM.

    Args:
        tenant_info: Enterprise/tenant context description.
        user_info: User identity, department, role, permissions.
        session_summary: Compressed conversation summary.
        recent_messages: Recent N messages (default: RECENT_MESSAGE_LIMIT).
        retrieved_knowledge: RAGFlow retrieval results as formatted text.
        user_question: The user's latest question.

    Returns:
        ContextAssembly ready to be converted to a prompt string.
    """
    context = context_manager.assemble(
        system_prompt=SYSTEM_PROMPT_TEMPLATE,
        tenant_context=tenant_info,
        user_context=user_info,
        session_summary=session_summary,
        recent_messages=recent_messages,
        retrieved_knowledge=retrieved_knowledge,
        user_question=user_question,
    )

    logger.info("Prompt assembled", extra={
        "system_tokens": context_manager.budgets["system"],
        "user_identity_tokens": context_manager.budgets["user_identity"],
        "summary_tokens": context_manager.budgets["summary"],
        "recent_messages_tokens": context_manager.budgets["recent_messages"],
        "knowledge_tokens": context_manager.budgets["retrieved_knowledge"],
        "total_tokens": context.total_tokens(),
        "recent_messages_count": len(context.recent_messages),
    })

    return context


def format_knowledge_for_prompt(chunks: List[Dict]) -> str:
    """Format RAGFlow chunks into a readable knowledge section."""
    if not chunks:
        return "（当前检索未找到相关知识）"

    lines = []
    for i, chunk in enumerate(chunks, 1):
        source = chunk.get("document_name", "未知文档")
        page = chunk.get("page_num")
        content = chunk.get("content", "")
        page_info = f" (第{page}页)" if page else ""
        lines.append(f"[{i}] 来源: {source}{page_info}\n{content}")

    return "\n\n".join(lines)


def build_messages_for_api(context: ContextAssembly) -> list:
    """Convert ContextAssembly to the messages list expected by the chat API."""
    prompt_text = context.to_prompt_string()
    return [
        {"role": "system", "content": prompt_text},
        {"role": "user", "content": context.user_question},
    ]
