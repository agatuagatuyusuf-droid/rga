"""Audit logging service for recording all operations."""

from sqlalchemy.orm import Session as DBSession
from app.models.retrieval_log import RetrievalLog
from app.models.model_call_log import ModelCallLog
from app.utils.id_generator import generate_id


def log_retrieval(
    db: DBSession,
    trace_id: str,
    tenant_id: str,
    user_id: str,
    session_id: str,
    query_text: str,
    kb_ids: list,
    results_count: int,
    sources: list,
    is_successful: bool,
    error_message: str = "",
    duration_ms: int = 0,
) -> RetrievalLog:
    """Log a knowledge retrieval operation."""
    import json
    log_entry = RetrievalLog(
        log_id=generate_id("retrieval"),
        trace_id=trace_id,
        tenant_id=tenant_id,
        user_id=user_id,
        session_id=session_id,
        query_text=query_text,
        kb_ids=json.dumps(kb_ids),
        results_count=results_count,
        sources_json=json.dumps(sources),
        is_successful=1 if is_successful else 0,
        error_message=error_message,
        duration_ms=duration_ms,
    )
    db.add(log_entry)
    db.commit()
    return log_entry


def log_model_call(
    db: DBSession,
    trace_id: str,
    tenant_id: str,
    user_id: str,
    session_id: str,
    model_name: str,
    prompt_tokens: int,
    completion_tokens: int,
    duration_ms: int,
    is_successful: bool,
    error_message: str = "",
) -> ModelCallLog:
    """Log a model API call."""
    log_entry = ModelCallLog(
        call_id=generate_id("modelcall"),
        trace_id=trace_id,
        tenant_id=tenant_id,
        user_id=user_id,
        session_id=session_id,
        model_name=model_name,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        duration_ms=duration_ms,
        is_successful=1 if is_successful else 0,
        error_message=error_message,
    )
    db.add(log_entry)
    db.commit()
    return log_entry
