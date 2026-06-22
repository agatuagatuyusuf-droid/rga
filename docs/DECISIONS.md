# Technical Decisions

## Decision Log

### 2026-06-22: Project Initialization

**Decision**: Restore project files from git commit 008e5b0

**Context**: The working tree was empty (only .gitkeep) after a "chore: reset repository for fresh start" commit. The original project code was in the initial commit.

**Rationale**: Without the project files, no work can be done. Restoring from git is the only way to get the codebase back.

---

### 2026-06-22: macOS Port Scope

**Decision**: Full macOS port with all required infrastructure files

**Context**: The project is a pure FastAPI web application with no Windows-specific code. However, the user requires all standard macOS port procedures including dependency splitting, platform compatibility layer, scripts, and documentation.

**Rationale**: Following the user's explicit requirements even though the codebase is already cross-platform. This ensures future-proofing and proper documentation.

---

### 2026-06-22: requirements-mac.txt vs requirements.txt

**Decision**: Created requirements-mac.txt with same dependencies as requirements.txt

**Context**: No Windows-only deps exist, but the port requires a macOS-specific requirements file.

**Rationale**: requirements-mac.txt ensures Mac users don't accidentally install Windows-only packages in the future.

---

### 2026-06-22: Platform Compatibility Layer

**Decision**: Created core/platform/runtime.py with is_windows(), is_macos(), is_linux(), safe_import(), windows_only(), feature_unavailable_message()

**Context**: Although the current codebase has no Windows-only imports, the platform layer provides future-proofing.

**Rationale**: Centralized platform detection prevents scattered platform checks across the codebase.

---

### 2026-06-22: Missing API Key Does Not Block Startup

**Decision**: The service starts without any API keys (MODEL_API_KEY, RAGFLOW_API_KEY)

**Context**: pydantic-settings provides defaults for all API keys. Missing keys only affect model calls and RAGFlow searches.

**Rationale**: Users should be able to start the Web service and see documentation/health endpoints without configuring API keys.

---

### 2026-06-22: Python 3.12 Requirement

**Decision**: The project requires Python 3.11+ (recommended 3.12)

**Context**: macOS ships with Python 3.9 by default. setup_mac.sh now detects and prefers python3.12/python3.11.

**Rationale**: The project uses modern Python features available in 3.11+.

---

### 2026-06-22: Windows Scripts Preservation

**Decision**: No Windows scripts were deleted (none existed)

**Context**: The project is a pure FastAPI web application without .bat/.ps1 files.

**Rationale**: All existing files are preserved. No destructive changes were made.
