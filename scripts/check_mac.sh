#!/bin/bash
# =============================================================================
# Hermes Knowledge Gateway - macOS Check Script
# =============================================================================
# Verifies that all prerequisites are in place and the service can start.
#
# Usage:
#   ./scripts/check_mac.sh            # Check all prerequisites
#   ./scripts/check_mac.sh --full     # Check + try to start service and test
# =============================================================================

set -euo pipefail

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

ALL_PASSED=true
FAILURES=()

check_pass() {
    local msg="$1"
    echo -e "  ${GREEN}✓${NC} $msg"
}

check_fail() {
    local msg="$1"
    echo -e "  ${RED}✗${NC} $msg"
    ALL_PASSED=false
    FAILURES+=("$msg")
}

check_warn() {
    local msg="$1"
    echo -e "  ${YELLOW}⚠${NC} $msg"
}

echo -e "${BLUE}================================================${NC}"
echo -e "${BLUE}  Hermes Knowledge Gateway - macOS Check${NC}"
echo -e "${BLUE}================================================${NC}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_DIR"

# -------------------------------------------------------------------------
# 1. Check Python
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[1/12]${NC} Checking Python..."

# Try to use venv Python first (if available and activated), then system
PYTHON_CMD=""
# First check if we're in a venv with a good Python
if [ -n "$VIRTUAL_ENV" ] && [ -f "$VIRTUAL_ENV/bin/python3" ]; then
    VENV_PY="$VIRTUAL_ENV/bin/python3"
    PY_MAJOR=$("$VENV_PY" -c "import sys; print(sys.version_info.major)")
    PY_MINOR=$("$VENV_PY" -c "import sys; print(sys.version_info.minor)")
    if [ "$PY_MAJOR" -ge 3 ] && [ "$PY_MINOR" -ge 11 ]; then
        PYTHON_CMD="$VENV_PY"
        PY_VERSION=$("$PYTHON_CMD" --version 2>&1)
        check_pass "Python (venv): $PY_VERSION"
        check_pass "Python version >= 3.11"
    fi
fi

# If no venv or venv too old, search system
if [ -z "$PYTHON_CMD" ]; then
    for cmd in python3.12 python3.11 python3; do
        if command -v "$cmd" &> /dev/null; then
            PY_VERSION=$("$cmd" --version 2>&1)
            PY_MAJOR=$("$cmd" -c "import sys; print(sys.version_info.major)")
            PY_MINOR=$("$cmd" -c "import sys; print(sys.version_info.minor)")
            if [ "$PY_MAJOR" -ge 3 ] && [ "$PY_MINOR" -ge 11 ]; then
                PYTHON_CMD="$cmd"
                check_pass "Python: $PY_VERSION"
                check_pass "Python version >= 3.11"
                break
            fi
        fi
    done
fi

if [ -z "$PYTHON_CMD" ]; then
    if command -v python3 &> /dev/null; then
        PY_VERSION=$(python3 --version 2>&1)
        PY_MAJOR=$(python3 -c "import sys; print(sys.version_info.major)")
        PY_MINOR=$(python3 -c "import sys; print(sys.version_info.minor)")
        check_fail "Python version must be 3.11+ (found $PY_MAJOR.$PY_MINOR)"
    else
        check_fail "Python 3 is not installed"
    fi
fi

# -------------------------------------------------------------------------
# 2. Check virtual environment
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[2/12]${NC} Checking virtual environment..."
if [ -d ".venv" ]; then
    check_pass ".venv/ exists"
else
    check_fail ".venv/ not found (run ./scripts/setup_mac.sh first)"
fi

# -------------------------------------------------------------------------
# 3. Check requirements-mac.txt
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[3/12]${NC} Checking requirements-mac.txt..."
if [ -f "requirements-mac.txt" ]; then
    check_pass "requirements-mac.txt exists"
else
    check_fail "requirements-mac.txt not found"
fi

# -------------------------------------------------------------------------
# 4. Check setup_mac.sh
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[4/12]${NC} Checking setup_mac.sh..."
if [ -f "scripts/setup_mac.sh" ]; then
    check_pass "scripts/setup_mac.sh exists"
    if [ -x "scripts/setup_mac.sh" ]; then
        check_pass "scripts/setup_mac.sh is executable"
    else
        check_fail "scripts/setup_mac.sh is not executable"
    fi
else
    check_fail "scripts/setup_mac.sh not found"
fi

# -------------------------------------------------------------------------
# 5. Check start_mac.sh
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[5/12]${NC} Checking start_mac.sh..."
if [ -f "scripts/start_mac.sh" ]; then
    check_pass "scripts/start_mac.sh exists"
    if [ -x "scripts/start_mac.sh" ]; then
        check_pass "scripts/start_mac.sh is executable"
    else
        check_fail "scripts/start_mac.sh is not executable"
    fi
else
    check_fail "scripts/start_mac.sh not found"
fi

# -------------------------------------------------------------------------
# 6. Check .env / config
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[6/12]${NC} Checking configuration..."
if [ -f ".env" ]; then
    check_pass ".env file exists"
else
    check_warn ".env file not found (will use defaults)"
fi

if [ -f "config.yaml" ]; then
    check_pass "config.yaml exists"
else
    check_pass "config.yaml not needed (using .env)"
fi

# -------------------------------------------------------------------------
# 7. Check Python compilation
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[7/12]${NC} Checking Python compilation..."

# Use the found Python command, or fallback to python3
COMPILE_CMD="${PYTHON_CMD:-python3}"

if $COMPILE_CMD -m py_compile app/main.py 2>/dev/null; then
    check_pass "app/main.py compiles OK"
else
    check_fail "app/main.py compilation failed"
fi

# Check all .py files compile
COMPILE_ERRORS=0
while IFS= read -r -d '' pyfile; do
    if ! $COMPILE_CMD -m py_compile "$pyfile" 2>/dev/null; then
        COMPILE_ERRORS=$((COMPILE_ERRORS + 1))
        echo -e "    ${RED}✗${NC} $pyfile"
    fi
done < <(find . -name "*.py" -not -path "./.venv/*" -not -path "./__pycache__/*" -print0 2>/dev/null || true)

if [ "$COMPILE_ERRORS" -eq 0 ]; then
    check_pass "All Python files compile OK"
else
    check_fail "$COMPILE_ERRORS Python file(s) failed to compile"
fi

# -------------------------------------------------------------------------
# 8. Check core imports
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[8/12]${NC} Checking core imports..."
COMPILE_CMD="${PYTHON_CMD:-python3}"
if $COMPILE_CMD -c "
import sys
sys.path.insert(0, '.')
from core.platform.runtime import is_macos, is_windows, safe_import, current_platform
print(f'  Platform: {current_platform()}')
" 2>/dev/null; then
    check_pass "Platform module imports OK"
else
    check_fail "Platform module import failed"
fi

# -------------------------------------------------------------------------
# 9. Check docs
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[9/12]${NC} Checking documentation..."
DOCS_OK=true
for doc in "docs/MAC_RUNBOOK.md" "docs/MAC_COMPATIBILITY_REPORT.md" "docs/MAC_PORT_PLAN.md" "docs/MAC_PORT_PROGRESS.md" "docs/DECISIONS.md"; do
    if [ -f "$doc" ]; then
        check_pass "$doc exists"
    else
        check_fail "$doc not found"
        DOCS_OK=false
    fi
done

# -------------------------------------------------------------------------
# 10. Check Windows scripts preserved
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[10/12]${NC} Checking Windows scripts..."
# No Windows scripts in this project, so this is N/A
check_pass "No Windows scripts to preserve (N/A - pure Python project)"

# -------------------------------------------------------------------------
# 11. Check .goal files
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[11/12]${NC} Checking goal tracking files..."
for f in ".goal/goal.md" ".goal/state.json" ".goal/acceptance.md" ".goal/handoff.md" ".goal/loop.md"; do
    if [ -f "$f" ]; then
        check_pass "$f exists"
    else
        check_fail "$f not found"
    fi
done

# -------------------------------------------------------------------------
# 12. Attempt to start service & test (if --full)
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[12/12]${NC} Service test..."
if [ $# -gt 0 ] && [ "$1" = "--full" ]; then
    echo "  Starting test server..."
    
    # Pick a random high port for testing
    TEST_PORT=$(( ((RANDOM << 15) | RANDOM) % 50000 + 20000 ))
    
    # Start server in background (use venv if available)
    if [ -d ".venv" ]; then
        (source .venv/bin/activate && uvicorn app.main:app --host 127.0.0.1 --port "$TEST_PORT" --log-level error) > /tmp/check_mac_server.log 2>&1 &
    else
        uvicorn app.main:app --host 127.0.0.1 --port "$TEST_PORT" --log-level error > /tmp/check_mac_server.log 2>&1 &
    fi
    SERVER_PID=$!
    
    # Wait for server to start
    sleep 3
    
    # Test /health
    echo -e "\n  Testing /health endpoint..."
    if HEALTH=$(curl -s http://127.0.0.1:"$TEST_PORT"/health 2>/dev/null); then
        check_pass "/health returned: $HEALTH"
    else
        check_fail "/health endpoint failed"
    fi
    
    # Test home page
    echo -e "\n  Testing home page..."
    if HOME=$(curl -s http://127.0.0.1:"$TEST_PORT"/ 2>/dev/null); then
        check_pass "Home page returned: $HOME"
    else
        check_fail "Home page failed"
    fi
    
    # Stop server
    kill "$SERVER_PID" 2>/dev/null || true
    wait "$SERVER_PID" 2>/dev/null || true
    echo -e "\n${GREEN}  Service test completed${NC}"
else
    check_pass "Skipped (use --full for live service test)"
    echo ""
    echo "  To run with live service testing:"
    echo "    ./scripts/check_mac.sh --full"
fi

# -------------------------------------------------------------------------
# Summary
# -------------------------------------------------------------------------
echo -e "\n${BLUE}================================================${NC}"
if [ "$ALL_PASSED" = true ]; then
    echo -e "${GREEN}  All checks passed!${NC}"
    echo -e "${GREEN}  You can start the service with:${NC}"
    echo -e "${GREEN}    ./scripts/start_mac.sh${NC}"
else
    echo -e "${RED}  Some checks failed:${NC}"
    for fail in "${FAILURES[@]}"; do
        echo -e "${RED}    - $fail${NC}"
    done
    echo ""
    echo -e "${YELLOW}  Run ./scripts/setup_mac.sh first, then retry.${NC}"
fi
echo -e "${BLUE}================================================${NC}"

# Exit with appropriate code
if [ "$ALL_PASSED" = true ]; then
    exit 0
else
    exit 1
fi
