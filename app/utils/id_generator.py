"""ID generator that produces traceable unique IDs."""

import uuid
import time
import random


def generate_id(prefix: str = "") -> str:
    """Generate a unique ID with optional prefix.

    Format: [prefix_]timestamp_random_shortuuid
    """
    ts = int(time.time() * 1000)
    rand = random.randint(100000, 999999)
    suffix = uuid.uuid4().hex[:8]
    if prefix:
        return f"{prefix}_{ts}_{rand}_{suffix}"
    return f"{ts}_{rand}_{suffix}"


def generate_trace_id() -> str:
    """Generate a unique trace ID for request tracing."""
    return generate_id("trace")


def generate_session_id() -> str:
    """Generate a unique session ID."""
    return generate_id("session")
