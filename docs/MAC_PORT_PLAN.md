# macOS Port Plan

## Overview
Port the Hermes Knowledge Gateway (Keji-agent) to run natively on macOS.

## Current State
The project is a FastAPI web application with:
- No Windows-specific dependencies
- No Windows-only imports
- Already cross-platform Python code
- Dependencies: fastapi, uvicorn, sqlalchemy, psycopg2-binary, alembic, redis, httpx, pydantic, etc.
- External requirements: PostgreSQL, Redis

## What Must Be Done

### Phase 0: Init Memory Files
- .goal/goal.md, state.json, acceptance.md, loop.md, handoff.md
- docs/MAC_PORT_PLAN.md

### Phase 1: Audit
- Audit requirements.txt for Windows-only deps
- Audit startup chain for Windows-only imports
- Document findings in docs/MAC_COMPATIBILITY_REPORT.md

### Phase 2: Dependency Split
- Create requirements-mac.txt
- Consider requirements-base.txt, requirements-optional.txt

### Phase 3: Platform Compatibility Layer
- Create core/platform/runtime.py
- Add is_windows(), is_macos(), is_linux(), safe_import(), etc.

### Phase 4: macOS Scripts
- scripts/setup_mac.sh
- scripts/start_mac.sh
- scripts/check_mac.sh
- chmod +x

### Phase 5: Startup Fixes
- Ensure no API key crash
- Ensure optional service failure doesn't crash main service
- Ensure Mac defaults to Web mode

### Phase 6: Final Verification Script
- scripts/check_goal.sh
- chmod +x

### Phase 7: Documentation
- docs/MAC_RUNBOOK.md
- Update README.md
- Update docs/DECISIONS.md

### Phase 8: Final Verification
- Run check_goal.sh
- Update state.json
- Output final report

## Timeline
All phases will be completed in a single continuous session.
