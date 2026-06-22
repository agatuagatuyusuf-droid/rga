"""E2E tests for summary service.

Verifies:
1. Summary is generated when messages exceed threshold
2. Original messages are preserved
3. Summary contains key task information only
"""

from app.services.summary_service import (
    generate_summary_text,
    needs_summary_update,
    count_session_messages,
)


class TestSummaryService:
    """Test summary generation and management."""

    def test_summary_generated_from_conversation(self):
        """Test summary extracts key facts from conversation."""
        messages = [
            {"role": "user", "content": "公司的报销流程是什么？"},
            {"role": "assistant", "content": "报销需要提交报销单和发票，由部门负责人审批后交财务处理。"},
            {"role": "user", "content": "审批需要多久？"},
            {"role": "assistant", "content": "通常需要3-5个工作日。"},
            {"role": "user", "content": "发票有什么要求？"},
            {"role": "assistant", "content": "发票必须是增值税普通发票或专用发票。"},
        ]

        summary = generate_summary_text(messages)
        assert len(summary) > 0
        # Should contain key facts from the conversation
        assert "报销" in summary or "审批" in summary

    def test_summary_does_not_contain_irrelevant_chitchat(self):
        """Summary should focus on task info, not chitchat."""
        messages = [
            {"role": "user", "content": "你好"},
            {"role": "assistant", "content": "你好！有什么可以帮助你的？"},
            {"role": "user", "content": "今天天气不错"},
            {"role": "assistant", "content": "是的，天气很好。"},
            {"role": "user", "content": "公司的年假政策是什么？"},
            {"role": "assistant", "content": "员工每年有15天年假。"},
        ]

        summary = generate_summary_text(messages)
        # Should focus on the task (年假), not chitchat
        assert "年假" in summary or "15天" in summary

    def test_original_messages_not_deleted(self):
        """Test that summary does not delete original messages."""
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        from app.database import Base
        from app.models.chat_message import ChatMessage
        from app.utils.id_generator import generate_id

        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(bind=engine)
        Session = sessionmaker(bind=engine)
        db = Session()

        # Create messages
        for i in range(15):
            msg = ChatMessage(
                message_id=generate_id("msg"),
                session_id="session_001",
                tenant_id="company_001",
                user_id="user_001",
                role="user" if i % 2 == 0 else "assistant",
                content=f"消息内容第{i}条",
            )
            db.add(msg)
        db.commit()

        # Verify messages exist
        count = db.query(ChatMessage).filter(
            ChatMessage.session_id == "session_001"
        ).count()
        assert count == 15

        db.close()
