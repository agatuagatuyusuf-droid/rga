"""Core chat service that orchestrates the entire Hermes chat flow.

Handles:
1. User/tenant verification
2. Session management
3. Knowledge retrieval via RAGFlow
4. Context assembly with budget enforcement
5. Model invocation with retry
6. Response formatting with sources
7. Logging and audit trail
"""

import json
from typing import List, Dict, Optional
from sqlalchemy.orm import Session as DBSession

from app.config import settings
from app.models.chat_session import ChatSession
from app.models.chat_message import ChatMessage
from app.models.model_call_log import ModelCallLog
from app.models.retrieval_log import RetrievalLog

from app.schemas.chat import ChatRequest, ChatResponse, SourceItem
from app.schemas.ragflow import RAGFlowSearchRequest

from app.services.auth_service import verify_tenant_access, verify_user_access
from app.services.user_service import get_user_with_relations
from app.services.permission_service import get_accessible_kb_ids
from app.models.knowledge_base import KnowledgeBase
from app.services.ragflow_client import ragflow_client
from app.services.model_client import model_client, ModelClientError
from app.services.prompt_builder import build_prompt, format_knowledge_for_prompt, build_messages_for_api
from app.services.summary_service import (
    get_summary_text,
    get_recent_messages_for_prompt,
    needs_summary_update,
    create_or_update_summary,
    get_session_messages,
)

from app.utils.id_generator import generate_id, generate_trace_id
from app.utils.logger import logger


class ChatServiceError(Exception):
    """Custom exception for chat service errors."""
    pass


def handle_chat(request: ChatRequest, db: DBSession) -> ChatResponse:
    """Handle a chat request from Hermes.

    This is the main entry point for the Hermes chat API.
    """
    trace_id = generate_trace_id()
    logger.info("Chat request received", extra={
        "tenant_id": request.tenant_id,
        "user_id": request.user_id,
        "session_id": request.session_id,
        "trace_id": trace_id,
        "message_preview": request.message[:100],
    })

    # Step 1: Verify tenant and user
    if not verify_tenant_access(request.tenant_id, db):
        raise ChatServiceError(f"企业 {request.tenant_id} 不存在或已停用")

    user_info = verify_user_access(request.tenant_id, request.user_id, db)
    if not user_info:
        raise ChatServiceError(f"用户 {request.user_id} 不存在或已停用")

    # Step 2: Get user relations (department, role)
    user_relations = get_user_with_relations(db, request.user_id, request.tenant_id)
    if not user_relations:
        raise ChatServiceError(f"用户 {request.user_id} 信息不完整")

    user = user_relations["user"]
    department = user_relations["department"]
    role = user_relations["role"]

    department_id = user.department_id
    role_id = user.role_id

    # Step 3: Ensure session exists
    session = db.query(ChatSession).filter(
        ChatSession.session_id == request.session_id,
        ChatSession.tenant_id == request.tenant_id,
    ).first()
    if not session:
        session = ChatSession(
            session_id=request.session_id,
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            title=request.message[:100],
            message_count=0,
            is_active=1,
        )
        db.add(session)
        db.commit()

    # Step 4: Save user message
    user_message = ChatMessage(
        message_id=generate_id("msg"),
        session_id=request.session_id,
        tenant_id=request.tenant_id,
        user_id=request.user_id,
        role="user",
        content=request.message,
        trace_id=trace_id,
    )
    db.add(user_message)
    session.message_count += 1
    db.commit()

    # Step 5: Get accessible knowledge bases
    accessible_kb_ids = get_accessible_kb_ids(
        db, request.tenant_id, role_id, department_id
    )
    kbs = db.query(KnowledgeBase).filter(
        KnowledgeBase.kb_id.in_(accessible_kb_ids),
        KnowledgeBase.is_active == 1,
    ).all() if accessible_kb_ids else []

    # Step 6: Search RAGFlow
    ragflow_dataset_ids = [kb.ragflow_dataset_id for kb in kbs if kb.ragflow_dataset_id]
    retrieved_chunks = []

    if ragflow_dataset_ids:
        search_request = RAGFlowSearchRequest(
            dataset_ids=ragflow_dataset_ids,
            query=request.message,
            top_k=5,
        )
        search_response = ragflow_client.search(search_request)

        # Log retrieval
        retrieval_log = RetrievalLog(
            log_id=generate_id("retrieval"),
            trace_id=trace_id,
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            session_id=request.session_id,
            query_text=request.message,
            kb_ids=json.dumps(accessible_kb_ids),
            results_count=len(search_response.results),
            sources_json=json.dumps([{
                "title": c.document_name,
                "page": c.page_num,
                "chunk_id": c.chunk_id,
                "score": c.score,
            } for c in search_response.results]),
            is_successful=1 if search_response.is_successful else 0,
            error_message=search_response.error_message if not search_response.is_successful else "",
            duration_ms=0,
        )
        db.add(retrieval_log)
        db.commit()

        if search_response.is_successful:
            retrieved_chunks = [
                {
                    "document_name": c.document_name,
                    "page_num": c.page_num,
                    "chunk_id": c.chunk_id,
                    "content": c.content,
                    "score": c.score,
                }
                for c in search_response.results
            ]
        else:
            logger.warning("RAGFlow search failed", extra={
                "trace_id": trace_id,
                "error": search_response.error_message,
            })

    # Step 7: Format knowledge for prompt
    knowledge_text = format_knowledge_for_prompt(retrieved_chunks)

    # Step 8: Build user context string
    dept_name = department.name if department else "未分配"
    role_name = role.name if role else "未分配"
    user_context_str = f"员工ID: {user.user_id}\n姓名: {user.name}\n部门: {dept_name}\n角色: {role_name}"

    tenant_context_str = f"企业ID: {request.tenant_id}"

    # Step 9: Get session summary and recent messages
    summary_text = get_summary_text(db, request.session_id)
    recent_messages = get_recent_messages_for_prompt(
        db, request.session_id, request.tenant_id,
        limit=settings.RECENT_MESSAGE_LIMIT,
    )

    # Step 10: Build prompt with budget enforcement
    context = build_prompt(
        tenant_info=tenant_context_str,
        user_info=user_context_str,
        session_summary=summary_text,
        recent_messages=recent_messages[:-1] if recent_messages else [],  # exclude current msg
        retrieved_knowledge=knowledge_text,
        user_question=request.message,
    )

    # Step 11: Call model
    api_messages = build_messages_for_api(context)
    model_result = None
    answer = ""
    model_error = None

    try:
        model_result = model_client.chat_completion(api_messages)
        answer = model_result["content"]
    except ModelClientError as e:
        model_error = str(e)
        answer = f"抱歉，模型调用暂时失败: {model_error}"
        logger.error("Model call failed in chat service", extra={
            "trace_id": trace_id,
            "error": model_error,
        })

    # Step 12: Log model call
    model_log = ModelCallLog(
        call_id=generate_id("modelcall"),
        trace_id=trace_id,
        tenant_id=request.tenant_id,
        user_id=request.user_id,
        session_id=request.session_id,
        model_name=settings.MODEL_NAME,
        prompt_tokens=model_result.get("prompt_tokens", 0) if model_result else 0,
        completion_tokens=model_result.get("completion_tokens", 0) if model_result else 0,
        duration_ms=model_result.get("duration_ms", 0) if model_result else 0,
        is_successful=1 if model_result else 0,
        error_message=model_error or "",
    )
    db.add(model_log)

    # Step 13: Save assistant message
    assistant_message = ChatMessage(
        message_id=generate_id("msg"),
        session_id=request.session_id,
        tenant_id=request.tenant_id,
        user_id=request.user_id,
        role="assistant",
        content=answer,
        sources=json.dumps([{
            "title": c["document_name"],
            "page": c.get("page_num"),
            "chunk_id": c["chunk_id"],
        } for c in retrieved_chunks]),
        trace_id=trace_id,
    )
    db.add(assistant_message)
    session.message_count += 1
    db.commit()

    # Step 14: Check if summary needs update
    if needs_summary_update(db, request.session_id):
        all_messages = get_session_messages(db, request.session_id, request.tenant_id)
        msg_dicts = [{"role": m.role, "content": m.content} for m in all_messages]
        create_or_update_summary(db, request.session_id, request.tenant_id, msg_dicts)

    # Step 15: Build response
    sources = [
        SourceItem(
            title=c.get("document_name", ""),
            page=c.get("page_num"),
            chunk_id=c.get("chunk_id", ""),
            score=c.get("score"),
        )
        for c in retrieved_chunks
    ]

    return ChatResponse(
        answer=answer,
        sources=sources,
        session_id=request.session_id,
        trace_id=trace_id,
    )
