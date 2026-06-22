#!/bin/bash
# =============================================================================
# Hermes Knowledge Gateway - macOS Startup Script
# =============================================================================
# Starts the FastAPI web service on macOS.
#
# Usage:
#   ./scripts/start_mac.sh            # Start on default port (8000)
#   ./scripts/start_mac.sh 8080       # Start on custom port
#   ./scripts/start_mac.sh 8080 0.0.0.0  # Start on custom port and host
# =============================================================================

set -euo pipefail

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# -------------------------------------------------------------------------
# Configuration
# -------------------------------------------------------------------------
# Allow port override from command line argument
PORT="${1:-8000}"
HOST="${2:-127.0.0.1}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

# -------------------------------------------------------------------------
# Check virtual environment
# -------------------------------------------------------------------------
if [ ! -d ".venv" ]; then
    echo -e "${RED}ERROR: Virtual environment not found.${NC}"
    echo "Please run ./scripts/setup_mac.sh first to set up the environment."
    exit 1
fi

source .venv/bin/activate

# -------------------------------------------------------------------------
# Check .env
# -------------------------------------------------------------------------
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Warning: .env file not found. Using defaults.${NC}"
    echo "Create .env from .env.example for proper configuration."
fi

# -------------------------------------------------------------------------
# Print startup info
# -------------------------------------------------------------------------
echo -e "${GREEN}================================================${NC}"
echo -e "${GREEN}  Hermes Knowledge Gateway${NC}"
echo -e "${GREEN}================================================${NC}"
echo ""
echo "  Host: $HOST"
echo "  Port: $PORT"
echo "  Docs: http://$HOST:$PORT/docs"
echo "  Health: http://$HOST:$PORT/health"
echo "  API: http://$HOST:$PORT/api/v1/chat"
echo ""

# -------------------------------------------------------------------------
# Start the service
# -------------------------------------------------------------------------
echo -e "${YELLOW}Starting service...${NC}"
echo ""

# Use exec so that signals (Ctrl+C) are properly handled
exec uvicorn app.main:app \
    --host "$HOST" \
    --port "$PORT" \
    --log-level info
