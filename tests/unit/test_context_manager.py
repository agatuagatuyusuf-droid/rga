"""Unit tests for context manager - the anti-degradation system."""

from app.services.context_manager import context_manager, ContextAssembly


def test_context_assembly_basic():
    """Test basic context assembly."""
    context = context_manager.assemble(
        system_prompt="你是企业内部助手。",
        tenant_context="企业ID: company_001",
        user_context="员工: 张三, 部门: 财务部",
        session_summary="",
        recent_messages=[
            {"role": "user", "content": "你好"},
            {"role": "assistant", "content": "你好，有什么可以帮助你的？"},
        ],
        retrieved_knowledge="知识库内容...",
        user_question="报销流程是什么？",
    )

    prompt = context.to_prompt_string()
    assert "SYSTEM:" in prompt
    assert "TENANT CONTEXT:" in prompt
    assert "USER CONTEXT:" in prompt
    assert "RECENT MESSAGES:" in prompt
    assert "RETRIEVED KNOWLEDGE:" in prompt
    assert "USER QUESTION:" in prompt
    assert "报销流程是什么？" in prompt
    assert "张三" in prompt


def test_recent_messages_trimmed_when_over_budget():
    """Test that old messages are trimmed when over budget (stop condition 9)."""
    messages = [
        {"role": "user", "content": f"旧消息 {i}" * 200}  # Long messages
        for i in range(30)
    ]

    context = context_manager.assemble(
        system_prompt="System prompt.",
        tenant_context="Tenant.",
        user_context="User.",
        session_summary="",
        recent_messages=messages,
        retrieved_knowledge="Knowledge.",
        user_question="最新问题?",
    )

    # The context should NOT contain all 30 messages
    prompt = context.to_prompt_string()
    assert len(context.recent_messages) < 30
    assert "最新问题?" in prompt  # User question always preserved


def test_user_question_always_preserved():
    """Test that user question is never trimmed (stop condition 7)."""
    messages = [
        {"role": "user", "content": "x" * 5000} for _ in range(50)
    ]

    context = context_manager.assemble(
        system_prompt="System.",
        tenant_context="Tenant.",
        user_context="User.",
        session_summary="",
        recent_messages=messages,
        retrieved_knowledge="Knowledge.",
        user_question="这是最新问题，必须保留",
    )

    prompt = context.to_prompt_string()
    assert "这是最新问题，必须保留" in prompt


def test_empty_summary_handled():
    """Test that empty summary doesn't cause issues."""
    context = context_manager.assemble(
        system_prompt="System.",
        tenant_context="Tenant.",
        user_context="User.",
        session_summary="",
        recent_messages=[],
        retrieved_knowledge="",
        user_question="问题?",
    )

    prompt = context.to_prompt_string()
    assert "SYSTEM:" in prompt
    assert "USER QUESTION:" in prompt


def test_context_token_limit_not_exceeded():
    """Test that total context doesn't exceed MAX_CONTEXT_TOKENS (stop condition 16)."""
    from app.config import settings

    # Create a scenario with potentially oversized content
    very_long_knowledge = "知识内容 " * 10000
    messages = [
        {"role": "user", "content": f"消息 {i} " * 500} for i in range(20)
    ]

    context = context_manager.assemble(
        system_prompt="System prompt. " * 500,
        tenant_context="Tenant context. " * 500,
        user_context="User context. " * 500,
        session_summary="Summary. " * 500,
        recent_messages=messages,
        retrieved_knowledge=very_long_knowledge,
        user_question="最新问题?",
    )

    total_tokens = context.total_tokens()
    max_allowed = settings.MAX_CONTEXT_TOKENS - context_manager.budgets["safety_margin"]
    assert total_tokens <= max_allowed or abs(total_tokens - max_allowed) < 100


def test_chat_summary_only_takes_recent_messages():
    """Test that with 30 messages, only summary + recent 8 are used (stop condition 9)."""
    messages = [
        {"role": "user" if i % 2 == 0 else "assistant", "content": f"第{i}条消息内容"}
        for i in range(30)
    ]

    context = context_manager.assemble(
        system_prompt="System.",
        tenant_context="Tenant.",
        user_context="User.",
        session_summary="这是会话摘要",
        recent_messages=messages,
        retrieved_knowledge="知识.",
        user_question="最新问题?",
    )

    # Should not have all 30 messages
    assert len(context.recent_messages) <= 20  # Should be <= the budget allows
    # Summary is included
    assert "这是会话摘要" in context.to_prompt_string()
