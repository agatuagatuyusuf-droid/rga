"""Session summary service for compressing long conversations.

Generates and stores summaries when a session exceeds the message threshold.
Summaries contain: task goals, confirmed facts, user preferences, unresolved questions.
"""

import json
from typing import List, Dict, Optional
from sqlalchemy.orm import Session as DBSession
from app.config import settings
from app.models.chat_message import ChatMessage
from app.models.chat_summary import ChatSummary
from app.utils.id_generator import generate_id
from app.utils.logger import logger


def get_session_messages(db: DBSession, session_id: str, tenant_id: str,
                         limit: int = None) -> List[ChatMessage]:
    """Get messages for a session, ordered by creation time."""
    query = db.query(ChatMessage).filter(
        ChatMessage.session_id == session_id,
        ChatMessage.tenant_id == tenant_id,
    ).order_by(ChatMessage.created_at.asc())

    if limit:
        query = query.limit(limit)

    return query.all()


def count_session_messages(db: DBSession, session_id: str) -> int:
    """Count total messages in a session."""
    return db.query(ChatMessage).filter(
        ChatMessage.session_id == session_id,
    ).count()


def get_current_summary(db: DBSession, session_id: str) -> Optional[ChatSummary]:
    """Get the latest summary for a session."""
    return db.query(ChatSummary).filter(
        ChatSummary.session_id == session_id,
    ).order_by(ChatSummary.updated_at.desc()).first()


def needs_summary_update(db: DBSession, session_id: str) -> bool:
    """Check if a session needs a summary update based on message count."""
    count = count_session_messages(db, session_id)
    return count >= settings.SUMMARY_TRIGGER_MESSAGE_COUNT


# Chitchat patterns to filter out
_CHITCHAT_PATTERNS = [
    "你好", "hello", "hi", "天气", "天气不错", "谢谢", "好的",
    "是的", "没错", "明白", "知道了", "再见", "拜拜", "嗯嗯",
    "哈哈", "呵呵", "好的好的", "ok", "OK",
]

# Greeting patterns that indicate a message is just chitchat
_GREETING_RESPONSES = [
    "你好！有什么可以帮助你的？", "你好！有什么可以帮你的？",
    "你好，有什么可以帮助你的？", "你好，有什么可以帮你的？",
]


def _is_chitchat(content: str) -> bool:
    """Check if a message is likely chitchat."""
    content_lower = content.lower().strip()
    for pattern in _CHITCHAT_PATTERNS:
        if pattern in content_lower:
            return True
    return False


def _is_substantive(content: str) -> bool:
    """Check if a message contains substantive content."""
    # Messages that ask about company policies, processes, etc.
    substantive_keywords = [
        "什么", "如何", "怎么", "为什么", "多少", "哪里",
        "流程", "制度", "政策", "规定", "规则", "标准",
        "报销", "请假", "年假", "加班", "薪酬", "工资",
        "报销单", "发票", "审批", "申请", "提交",
        "部门", "岗位", "职责", "权限",
    ]
    content_lower = content.lower()
    for kw in substantive_keywords:
        if kw in content_lower:
            return True
    # Long messages are usually substantive
    if len(content) > 30:
        return True
    return False


def generate_summary_text(messages: List[Dict[str, str]]) -> str:
    """Generate a summary text from conversation messages.

    In production, this would use the LLM to generate a smart summary.
    For now, uses a heuristic approach with chitchat filtering.
    """
    if not messages:
        return ""

    # Extract key information from conversation, skipping chitchat
    facts = []
    user_preferences = []
    unresolved = []

    for msg in messages:
        content = msg.get("content", "")
        role = msg.get("role", "")

        # Skip chitchat
        if _is_chitchat(content) and not _is_substantive(content):
            continue

        if role == "user":
            # User messages with questions are key
            if "?" in content or "？" in content or _is_substantive(content):
                unresolved.append(content)
        elif role == "assistant" and content:
            # Skip greeting-only responses
            if content.strip() in _GREETING_RESPONSES:
                continue
            # Take first sentence as a potential fact
            first_sentence = content.split("。")[0].split(".")[0]
            # Only keep if it's substantive (not chitchat response)
            if len(first_sentence) > 8 and _is_substantive(first_sentence):
                facts.append(first_sentence)

    summary_parts = []
    if facts:
        summary_parts.append(f"已确认事实: {'; '.join(facts[:5])}")
    if user_preferences:
        summary_parts.append(f"用户偏好: {'; '.join(user_preferences[:3])}")
    if unresolved:
        summary_parts.append(f"待解决问题: {'; '.join(unresolved[:3])}")

    return "\n".join(summary_parts) if summary_parts else "对话已进行多轮，尚未提取关键信息。"


def create_or_update_summary(db: DBSession, session_id: str, tenant_id: str,
                             messages: List[Dict[str, str]]) -> ChatSummary:
    """Create or update a session summary."""
    summary_text = generate_summary_text(messages)

    existing = get_current_summary(db, session_id)
    if existing:
        existing.summary_text = summary_text
        existing.version = str(int(existing.version) + 1 if existing.version.isdigit() else 1)
        db.commit()
        db.refresh(existing)
        logger.info("Updated session summary", extra={
            "session_id": session_id,
            "version": existing.version,
        })
        return existing

    summary = ChatSummary(
        summary_id=generate_id("summary"),
        session_id=session_id,
        tenant_id=tenant_id,
        summary_text=summary_text,
        version="1",
    )
    db.add(summary)
    db.commit()
    db.refresh(summary)
    logger.info("Created session summary", extra={
        "session_id": session_id,
        "version": summary.version,
    })
    return summary


def get_summary_text(db: DBSession, session_id: str) -> str:
    """Get the summary text for a session (or empty string if none)."""
    summary = get_current_summary(db, session_id)
    return summary.summary_text if summary else ""


def get_recent_messages_for_prompt(
    db: DBSession, session_id: str, tenant_id: str, limit: int = None
) -> List[Dict[str, str]]:
    """Get recent messages formatted for prompt inclusion."""
    if limit is None:
        limit = settings.RECENT_MESSAGE_LIMIT

    messages = get_session_messages(db, session_id, tenant_id, limit=limit)
    return [
        {"role": msg.role, "content": msg.content}
        for msg in messages[-limit:]
    ]
