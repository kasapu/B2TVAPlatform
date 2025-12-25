#!/bin/bash

# B2T Voice Platform - Quick Start Script
# This script helps you verify prerequisites and start the platform

set -e

echo "🚀 B2T Voice Platform - Quick Start"
echo "===================================="
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo "📋 Checking prerequisites..."
echo ""

# Check Docker
if command -v docker &> /dev/null; then
    echo -e "${GREEN}✓${NC} Docker installed: $(docker --version)"
else
    echo -e "${RED}✗${NC} Docker not found. Please install Docker Desktop."
    exit 1
fi

# Check Docker Compose
if command -v docker-compose &> /dev/null; then
    echo -e "${GREEN}✓${NC} Docker Compose installed: $(docker-compose --version)"
else
    echo -e "${RED}✗${NC} Docker Compose not found. Please install it."
    exit 1
fi

# Check Python
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✓${NC} Python installed: $PYTHON_VERSION"
else
    echo -e "${RED}✗${NC} Python 3 not found. Please install Python 3.11+."
    exit 1
fi

# Check if .env exists
echo ""
echo "🔑 Checking configuration..."
if [ -f "backend/.env" ]; then
    echo -e "${GREEN}✓${NC} backend/.env file exists"

    # Check if API keys are configured
    if grep -q "your_openai_key_here" backend/.env || grep -q "your_anthropic_key_here" backend/.env; then
        echo -e "${YELLOW}⚠${NC}  API keys need to be configured in backend/.env"
        echo "   Edit backend/.env and add your actual API keys"
        exit 1
    else
        echo -e "${GREEN}✓${NC} API keys appear to be configured"
    fi
else
    echo -e "${YELLOW}⚠${NC}  backend/.env not found"
    echo "   Creating from backend/.env.example..."
    cp backend/.env.example backend/.env
    echo -e "${YELLOW}⚠${NC}  Please edit backend/.env and add your API keys, then run this script again"
    exit 1
fi

echo ""
echo "✅ All prerequisites met!"
echo ""

# Ask to start services
read -p "Start Docker containers (PostgreSQL + Redis)? [y/N] " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🐳 Starting Docker containers..."
    cd backend
    docker-compose up -d

    echo ""
    echo "⏳ Waiting for containers to be healthy (10 seconds)..."
    sleep 10

    docker-compose ps

    echo ""
    echo -e "${GREEN}✓${NC} Docker containers started!"
    cd ..
fi

echo ""
echo "📚 Next steps:"
echo ""
echo "1. Initialize database:"
echo "   cd backend"
echo "   source venv/bin/activate  # or: python3 -m venv venv && source venv/bin/activate"
echo "   pip install -r requirements.txt"
echo "   alembic upgrade head"
echo "   python -m app.utils.seed_data"
echo ""
echo "2. Start backend:"
echo "   uvicorn app.main:app --reload"
echo ""
echo "3. In a new terminal, start ngrok:"
echo "   ngrok http 8000"
echo ""
echo "4. Follow the complete testing guide:"
echo "   cat TESTING_GUIDE.md"
echo ""
echo "Happy testing! 🎉"
