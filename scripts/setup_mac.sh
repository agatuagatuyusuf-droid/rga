#!/bin/bash
# =============================================================================
# Hermes Knowledge Gateway - macOS Setup Script
# =============================================================================
# This script sets up the Python virtual environment and installs all
# dependencies needed to run the Hermes Knowledge Gateway on macOS natively.
#
# Usage:
#   ./scripts/setup_mac.sh
#
# Prerequisites:
#   - Python 3.11+ (recommended: Python 3.12)
#   - pip
# =============================================================================

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}================================================${NC}"
echo -e "${BLUE}  Hermes Knowledge Gateway - macOS Setup${NC}"
echo -e "${BLUE}================================================${NC}"

# -------------------------------------------------------------------------
# Step 1: Find and check Python version
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[1/8]${NC} Checking Python version..."

# Try to find the best Python version available
PYTHON_CMD=""
for cmd in python3.12 python3.11 python3; do
    if command -v "$cmd" &> /dev/null; then
        PY_VERSION=$("$cmd" --version 2>&1 | cut -d' ' -f2)
        PY_MAJOR=$(echo "$PY_VERSION" | cut -d. -f1)
        PY_MINOR=$(echo "$PY_VERSION" | cut -d. -f2)
        if [ "$PY_MAJOR" -ge 3 ] && [ "$PY_MINOR" -ge 11 ]; then
            PYTHON_CMD="$cmd"
            echo "  Found $cmd ($PY_VERSION)"
            break
        fi
    fi
done

if [ -z "$PYTHON_CMD" ]; then
    # Check if python3 exists but is too old
    if command -v python3 &> /dev/null; then
        PY_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
        echo -e "${RED}ERROR: Python 3.11+ is required. You have $PY_VERSION.${NC}"
    else
        echo -e "${RED}ERROR: Python 3 is not installed.${NC}"
    fi
    echo "  Please install Python 3.12:"
    echo "    brew install python@3.12"
    echo "  Or download from: https://www.python.org/downloads/"
    exit 1
fi

PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | cut -d' ' -f2)
PYTHON_MAJOR=$(echo "$PYTHON_VERSION" | cut -d. -f1)
PYTHON_MINOR=$(echo "$PYTHON_VERSION" | cut -d. -f2)

echo "  Using: $PYTHON_CMD (Python $PYTHON_VERSION)"

if [ "$PYTHON_MINOR" -lt 12 ]; then
    echo -e "${YELLOW}  Warning: Python 3.12 is recommended.${NC}"
    echo "  Consider upgrading: brew install python@3.12"
fi

echo -e "${GREEN}  ✓ Python version OK${NC}"

# -------------------------------------------------------------------------
# Step 2: Determine script directory and project root
# -------------------------------------------------------------------------
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_DIR"

echo -e "\n${YELLOW}[2/8]${NC} Working directory: $PROJECT_DIR"

# -------------------------------------------------------------------------
# Step 3: Create virtual environment
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[3/8]${NC} Creating Python virtual environment..."

if [ -d ".venv" ]; then
    echo "  Virtual environment already exists at .venv/"
else
    $PYTHON_CMD -m venv .venv
    echo -e "${GREEN}  ✓ Virtual environment created${NC}"
fi

# -------------------------------------------------------------------------
# Step 4: Activate virtual environment
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[4/8]${NC} Activating virtual environment..."
source .venv/bin/activate

# Verify activation
if [ "$VIRTUAL_ENV" = "" ]; then
    echo -e "${RED}ERROR: Failed to activate virtual environment.${NC}"
    exit 1
fi
echo -e "${GREEN}  ✓ Virtual environment activated: $VIRTUAL_ENV${NC}"

# -------------------------------------------------------------------------
# Step 5: Upgrade pip
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[5/8]${NC} Upgrading pip..."
python3 -m pip install --upgrade pip --quiet
echo -e "${GREEN}  ✓ pip upgraded${NC}"

# -------------------------------------------------------------------------
# Step 6: Install requirements
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[6/8]${NC} Installing dependencies from requirements-mac.txt..."

if [ ! -f "requirements-mac.txt" ]; then
    echo -e "${RED}ERROR: requirements-mac.txt not found in $PROJECT_DIR${NC}"
    exit 1
fi

pip install -r requirements-mac.txt --quiet
echo -e "${GREEN}  ✓ Dependencies installed${NC}"

# -------------------------------------------------------------------------
# Step 7: Create .env from template if not exists
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[7/8]${NC} Checking configuration files..."

# .env file
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo -e "${GREEN}  ✓ Created .env from .env.example${NC}"
        echo -e "${YELLOW}  ⚠  Please edit .env and configure your settings${NC}"
        echo "       Minimum required: DATABASE_URL, RAGFLOW_BASE_URL (if using RAGFlow)"
        echo "       Model API can be configured later."
    else
        echo -e "${YELLOW}  ⚠  .env.example not found. Creating minimal .env${NC}"
        cat > .env << 'EOF'
# Database - change to your PostgreSQL connection
DATABASE_URL=postgresql://hermes:hermes@localhost:5432/hermes_gateway

# Redis
REDIS_URL=redis://localhost:6379/0

# RAGFlow (optional - service starts without it)
RAGFLOW_BASE_URL=http://localhost:9380
RAGFLOW_API_KEY=

# Model API (optional - service starts without it)
MODEL_BASE_URL=http://localhost:8001/v1
MODEL_API_KEY=
MODEL_NAME=qwen-27b-chat

# Server
HOST=127.0.0.1
PORT=8000
EOF
        echo -e "${GREEN}  ✓ Created .env with default values${NC}"
    fi
else
    echo -e "${GREEN}  ✓ .env already exists${NC}"
fi

# Create data/ and logs/ directories
mkdir -p data logs
echo -e "${GREEN}  ✓ Created data/ and logs/ directories${NC}"

# -------------------------------------------------------------------------
# Step 8: Verify setup
# -------------------------------------------------------------------------
echo -e "\n${YELLOW}[8/8]${NC} Verifying setup..."

# Test Python imports
python3 -c "
from core.platform.runtime import is_macos, is_windows, safe_import, current_platform
print(f'  Platform: {current_platform()}')
print(f'  macOS: {is_macos()}')
print(f'  Windows: {is_windows()}')
print('  Platform module: OK')
" 2>/dev/null && echo -e "${GREEN}  ✓ Platform module verified${NC}" || echo -e "${YELLOW}  ⚠  Platform module check skipped${NC}"

python3 -c "
from fastapi import FastAPI
from sqlalchemy import create_engine
from pydantic import BaseModel
print('  Core imports: OK')
" 2>/dev/null && echo -e "${GREEN}  ✓ Core imports verified${NC}" || echo -e "${RED}  ✗ Core imports failed${NC}"

# -------------------------------------------------------------------------
# Done
# -------------------------------------------------------------------------
echo -e "\n${GREEN}================================================${NC}"
echo -e "${GREEN}  Setup complete!${NC}"
echo -e "${GREEN}================================================${NC}"
echo ""
echo "  To start the service, run:"
echo "    ./scripts/start_mac.sh"
echo ""
echo "  Or with a custom port:"
echo "    ./scripts/start_mac.sh 8080"
echo ""
echo "  To activate the virtual environment manually:"
echo "    source .venv/bin/activate"
echo ""
echo "  To verify the setup:"
echo "    ./scripts/check_mac.sh"
echo ""
